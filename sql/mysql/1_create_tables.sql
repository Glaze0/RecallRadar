-- Run once. Makes an empty database with two empty tables.
CREATE DATABASE IF NOT EXISTS recallradar CHARACTER SET utf8mb4;
USE recallradar;

DROP TABLE IF EXISTS complaints;
CREATE TABLE complaints (
  id            INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  odino         VARCHAR(9),      -- incident number, repeats if several parts failed
  make          VARCHAR(25),
  model         VARCHAR(256),
  model_year    SMALLINT,
  component_raw VARCHAR(128),    -- part of the car, as NHTSA wrote it
  failed_on     DATE,            -- when the problem happened
  received_on   DATE,            -- when NHTSA received the complaint
  added_on      DATE,            -- when it appeared in the public file
  known_on      DATE,            -- the later of the two dates above
  crash         CHAR(1),
  fire          CHAR(1),
  injured       SMALLINT,
  deaths        SMALLINT,
  miles         INT,
  state         CHAR(2),
  prod_type     VARCHAR(4),      -- V = vehicle, T = tyre, C = child seat, E = equipment
  story         TEXT             -- what the owner wrote
);

DROP TABLE IF EXISTS recalls;
CREATE TABLE recalls (
  id            INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  campaign      VARCHAR(12),
  make          VARCHAR(25),
  model         VARCHAR(256),
  model_year    SMALLINT,
  component_raw VARCHAR(256),
  recall_type   VARCHAR(4),
  vehicles      INT,
  influenced_by VARCHAR(4),
  reported_on   DATE,
  defect        TEXT
);
