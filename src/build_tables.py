"""Raw text files -> typed Parquet tables."""
from itertools import islice
from pathlib import Path
import duckdb

OUT = Path("data/clean")

CMPL = """CMPLID ODINO MFR_NAME MAKETXT MODELTXT YEARTXT CRASH FAILDATE FIRE INJURED DEATHS
COMPDESC CITY STATE VIN DATEA LDATE MILES OCCURENCES CDESCR CMPL_TYPE POLICE_RPT_YN PURCH_DT
ORIG_OWNER_YN ANTI_BRAKES_YN CRUISE_CONT_YN NUM_CYLS DRIVE_TRAIN FUEL_SYS FUEL_TYPE TRANS_TYPE
VEH_SPEED DOT TIRE_SIZE LOC_OF_TIRE TIRE_FAIL_TYPE ORIG_EQUIP_YN MANUF_DT SEAT_TYPE
RESTRAINT_TYPE DEALER_NAME DEALER_TEL DEALER_CITY DEALER_STATE DEALER_ZIP PROD_TYPE REPAIRED_YN
MEDICAL_ATTN VEHICLES_TOWED_YN STATE_OF_INCIDENT VEHICLE_OPERATOR""".split()

RCL = """RECORD_ID CAMPNO MAKETXT MODELTXT YEARTXT MFGCAMPNO COMPNAME MFGNAME BGMAN ENDMAN
RCLTYPECD POTAFF ODATE INFLUENCED_BY MFGTXT RCDATE DATEA RPNO FMVSS DESC_DEFECT
CONEQUENCE_DEFECT CORRECTIVE_ACTION NOTES RCL_CMPT_ID""".split()


def check_width(path, names, allow_extra=False):
    """Stop if the file no longer has the columns we expect."""
    with open(path, encoding="latin-1") as f:
        width = max(len(line.rstrip("\r\n").split("\t")) for line in islice(f, 1000))
    if width > len(names) and allow_extra:
        extra = [f"EXTRA_{i}" for i in range(len(names) + 1, width + 1)]
        print(f"{path.name}: {len(extra)} new column(s) at the end. Look them up in RCL.txt.")
        return names + extra
    if width != len(names):
        raise SystemExit(f"{path.name}: expected {len(names)} columns, found {width}. "
                         "Read the field guide and update the list.")
    return names


def scan(paths, names):
    cols = ", ".join(f"'{n}': 'VARCHAR'" for n in names)
    files = ", ".join(f"'{p.as_posix()}'" for p in paths)
    return (f"read_csv([{files}], delim='\t', header=false, quote='', escape='', "
            f"encoding='latin-1', null_padding=true, columns={{{cols}}})")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    RAW = sorted(p for p in Path("data/raw").iterdir() if p.is_dir())[-1]   # newest download
    complaints = sorted(RAW.glob("COMPLAINTS*.txt"))
    recalls = sorted(RAW.glob("FLAT_RCL*.txt"))
    for p in complaints: check_width(p, CMPL)
    rcl = check_width(recalls[0], RCL, allow_extra=True)

    con = duckdb.connect()
    day = lambda c: f"try_strptime({c}, '%Y%m%d')::DATE"
    con.sql(f"""COPY (
        SELECT ODINO AS odino, upper(trim(MAKETXT)) AS make, upper(trim(MODELTXT)) AS model,
               TRY_CAST(YEARTXT AS INT) AS model_year, upper(trim(COMPDESC)) AS component_raw,
               {day('FAILDATE')} AS failed_on, {day('LDATE')} AS received_on, {day('DATEA')} AS added_on,
               greatest({day('LDATE')}, {day('DATEA')}) AS known_on,
               CRASH = 'Y' AS crash, FIRE = 'Y' AS fire,
               TRY_CAST(INJURED AS INT) AS injured, TRY_CAST(DEATHS AS INT) AS deaths,
               TRY_CAST(MILES AS INT) AS miles, STATE AS state, CDESCR AS story
        FROM {scan(complaints, CMPL)}
        WHERE PROD_TYPE = 'V' AND YEARTXT <> '9999'
    ) TO '{OUT.as_posix()}/complaints.parquet' (FORMAT parquet)""")
    con.sql(f"""COPY (
        SELECT CAMPNO AS campaign, upper(trim(MAKETXT)) AS make, upper(trim(MODELTXT)) AS model,
               TRY_CAST(YEARTXT AS INT) AS model_year, upper(trim(COMPNAME)) AS component_raw,
               {day('RCDATE')} AS reported_on, TRY_CAST(POTAFF AS INT) AS vehicles,
               INFLUENCED_BY AS influenced_by, DESC_DEFECT AS defect
        FROM {scan(recalls, rcl)}
        WHERE RCLTYPECD = 'V' AND YEARTXT <> '9999'
    ) TO '{OUT.as_posix()}/recalls.parquet' (FORMAT parquet)""")
    for t in ("complaints", "recalls"):
        print(t, con.sql(f"SELECT count(*) FROM '{OUT.as_posix()}/{t}.parquet'").fetchall()[0][0], "rows")


if __name__ == "__main__":
    main()
