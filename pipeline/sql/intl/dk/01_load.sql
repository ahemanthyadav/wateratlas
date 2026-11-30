-- Load the raw GEUS downloads (JSON arrays of WFS feature properties / REST rows).
-- Staging only: 02_prepare.sql turns these into typed tables.

CREATE TABLE plant_raw AS SELECT * FROM read_json('${plants}', format = 'array', sample_size = -1);
CREATE TABLE analysis_raw AS SELECT * FROM read_json('${analyses}', format = 'array', sample_size = -1);
CREATE TABLE group_raw AS SELECT * FROM read_json('${groups}', format = 'array', sample_size = -1);
CREATE TABLE muni_raw AS SELECT * FROM read_json('${municipalities}', format = 'array', sample_size = -1);
CREATE TABLE www_raw AS SELECT * FROM read_json('${www}', format = 'array', sample_size = -1,
    columns = {plantid: 'BIGINT', www: 'VARCHAR'});
CREATE TABLE lead_raw AS SELECT * FROM read_json('${lead}', format = 'array', sample_size = -1,
    columns = {sampleid: 'BIGINT', plantid: 'BIGINT', amount: 'DOUBLE', attribute: 'VARCHAR',
               unit_desc: 'VARCHAR', qualitycontrol: 'INTEGER'});
CREATE TABLE lead_sample_raw AS SELECT * FROM read_json('${lead_samples}', format = 'array', sample_size = -1,
    columns = {sampleid: 'BIGINT', plantid: 'BIGINT', sampledate: 'VARCHAR', samplesite: 'VARCHAR',
               pipesite: 'VARCHAR', purpose_desc: 'VARCHAR', samplestatus: 'INTEGER', project: 'VARCHAR'});
