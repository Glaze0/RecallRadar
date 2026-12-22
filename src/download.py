"""Download NHTSA files into data/raw/<today>/ and unzip them."""
from datetime import date
from pathlib import Path
import zipfile
import requests

BASE = "https://static.nhtsa.gov/odi/ffdd/"
FILES = [
    "cmpl/COMPLAINTS_RECEIVED_2015-2019.zip",
    "cmpl/COMPLAINTS_RECEIVED_2020-2024.zip",
    "cmpl/COMPLAINTS_RECEIVED_2025-2026.zip",
    "rcl/FLAT_RCL_POST_2010.zip",
]

folder = Path("data/raw") / date.today().isoformat()
folder.mkdir(parents=True, exist_ok=True)

for name in FILES:
    target = folder / Path(name).name
    if not target.exists():
        with requests.get(BASE + name, stream=True, timeout=60) as r:
            r.raise_for_status()
            with open(target, "wb") as f:
                for chunk in r.iter_content(1_000_000):
                    f.write(chunk)
    with zipfile.ZipFile(target) as z:
        z.extractall(folder)
        print(target.name, "->", z.namelist())
