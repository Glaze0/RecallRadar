-- Copy the four .txt files into MySQL's Uploads folder first.
-- Run one statement at a time: click inside it, then press Ctrl+Enter.
USE recallradar;

-- File 1 of 4
LOAD DATA INFILE 'C:/ProgramData/MySQL/MySQL Server 8.0/Uploads/COMPLAINTS_RECEIVED_2015-2019.txt'
IGNORE INTO TABLE complaints
CHARACTER SET latin1
FIELDS TERMINATED BY '\t' ESCAPED BY ''
LINES TERMINATED BY '\n'
(@skip, odino, @skip, @make, @model, @year, @crash, @faildate, @fire, @injured,
 @deaths, @component, @skip, @state, @skip, @datea, @ldate, @miles, @skip, story,
 @skip, @skip, @skip, @skip, @skip, @skip, @skip, @skip, @skip, @skip, @skip, @skip, @skip,
 @skip, @skip, @skip, @skip, @skip, @skip, @skip, @skip, @skip, @skip, @skip, @skip, @prod_type,
 @skip, @skip, @skip, @skip, @skip)
SET make          = UPPER(TRIM(@make)),
    model         = UPPER(TRIM(@model)),
    model_year    = NULLIF(@year, ''),
    component_raw = UPPER(TRIM(@component)),
    failed_on     = STR_TO_DATE(NULLIF(@faildate, ''), '%Y%m%d'),
    received_on   = STR_TO_DATE(NULLIF(@ldate, ''), '%Y%m%d'),
    added_on      = STR_TO_DATE(NULLIF(@datea, ''), '%Y%m%d'),
    known_on      = GREATEST(COALESCE(received_on, added_on), COALESCE(added_on, received_on)),
    crash = @crash, fire = @fire, state = @state, prod_type = TRIM(@prod_type),
    injured = NULLIF(@injured, ''), deaths = NULLIF(@deaths, ''), miles = NULLIF(@miles, '');

-- File 2 of 4
LOAD DATA INFILE 'C:/ProgramData/MySQL/MySQL Server 8.0/Uploads/COMPLAINTS_RECEIVED_2020-2024.txt'
IGNORE INTO TABLE complaints
CHARACTER SET latin1
FIELDS TERMINATED BY '\t' ESCAPED BY ''
LINES TERMINATED BY '\n'
(@skip, odino, @skip, @make, @model, @year, @crash, @faildate, @fire, @injured,
 @deaths, @component, @skip, @state, @skip, @datea, @ldate, @miles, @skip, story,
 @skip, @skip, @skip, @skip, @skip, @skip, @skip, @skip, @skip, @skip, @skip, @skip, @skip,
 @skip, @skip, @skip, @skip, @skip, @skip, @skip, @skip, @skip, @skip, @skip, @skip, @prod_type,
 @skip, @skip, @skip, @skip, @skip)
SET make          = UPPER(TRIM(@make)),
    model         = UPPER(TRIM(@model)),
    model_year    = NULLIF(@year, ''),
    component_raw = UPPER(TRIM(@component)),
    failed_on     = STR_TO_DATE(NULLIF(@faildate, ''), '%Y%m%d'),
    received_on   = STR_TO_DATE(NULLIF(@ldate, ''), '%Y%m%d'),
    added_on      = STR_TO_DATE(NULLIF(@datea, ''), '%Y%m%d'),
    known_on      = GREATEST(COALESCE(received_on, added_on), COALESCE(added_on, received_on)),
    crash = @crash, fire = @fire, state = @state, prod_type = TRIM(@prod_type),
    injured = NULLIF(@injured, ''), deaths = NULLIF(@deaths, ''), miles = NULLIF(@miles, '');

-- File 3 of 4
LOAD DATA INFILE 'C:/ProgramData/MySQL/MySQL Server 8.0/Uploads/COMPLAINTS_RECEIVED_2025-2026.txt'
IGNORE INTO TABLE complaints
CHARACTER SET latin1
FIELDS TERMINATED BY '\t' ESCAPED BY ''
LINES TERMINATED BY '\n'
(@skip, odino, @skip, @make, @model, @year, @crash, @faildate, @fire, @injured,
 @deaths, @component, @skip, @state, @skip, @datea, @ldate, @miles, @skip, story,
 @skip, @skip, @skip, @skip, @skip, @skip, @skip, @skip, @skip, @skip, @skip, @skip, @skip,
 @skip, @skip, @skip, @skip, @skip, @skip, @skip, @skip, @skip, @skip, @skip, @skip, @prod_type,
 @skip, @skip, @skip, @skip, @skip)
SET make          = UPPER(TRIM(@make)),
    model         = UPPER(TRIM(@model)),
    model_year    = NULLIF(@year, ''),
    component_raw = UPPER(TRIM(@component)),
    failed_on     = STR_TO_DATE(NULLIF(@faildate, ''), '%Y%m%d'),
    received_on   = STR_TO_DATE(NULLIF(@ldate, ''), '%Y%m%d'),
    added_on      = STR_TO_DATE(NULLIF(@datea, ''), '%Y%m%d'),
    known_on      = GREATEST(COALESCE(received_on, added_on), COALESCE(added_on, received_on)),
    crash = @crash, fire = @fire, state = @state, prod_type = TRIM(@prod_type),
    injured = NULLIF(@injured, ''), deaths = NULLIF(@deaths, ''), miles = NULLIF(@miles, '');

-- File 4 of 4: recalls
LOAD DATA INFILE 'C:/ProgramData/MySQL/MySQL Server 8.0/Uploads/FLAT_RCL_POST_2010.txt'
IGNORE INTO TABLE recalls
CHARACTER SET latin1
FIELDS TERMINATED BY '\t' ESCAPED BY ''
LINES TERMINATED BY '\n'
(@skip, campaign, @make, @model, @year, @skip, @component, @skip, @skip, @skip,
 recall_type, @vehicles, @skip, influenced_by, @skip, @rcdate, @skip, @skip, @skip, defect,
 @skip, @skip, @skip, @skip, @skip, @skip)
SET make          = UPPER(TRIM(@make)),
    model         = UPPER(TRIM(@model)),
    model_year    = NULLIF(@year, ''),
    component_raw = UPPER(TRIM(@component)),
    vehicles      = NULLIF(@vehicles, ''),
    reported_on   = STR_TO_DATE(NULLIF(@rcdate, ''), '%Y%m%d');

-- Keep vehicles only, with a known model year
SET SQL_SAFE_UPDATES = 0;
DELETE FROM complaints WHERE prod_type <> 'V' OR prod_type IS NULL OR model_year IS NULL OR model_year = 9999;
DELETE FROM recalls    WHERE recall_type <> 'V' OR recall_type IS NULL OR model_year IS NULL OR model_year = 9999;
SET SQL_SAFE_UPDATES = 1;

-- Indexes make the questions run faster
ALTER TABLE complaints
  ADD INDEX idx_part (known_on, component_raw, odino),
  ADD INDEX idx_vehicle (make, model, model_year, known_on);
