-- Load one year of the ministry's "eau distribuée" files (one call per year).
--
-- PLV      one row per (sample, supply zone): a sample taken upstream (plant,
--          transfer main) is reported once for every zone it feeds.
-- RESULT   one row per analysis result, joined to PLV on referenceprel.
-- COM_UDI  commune <-> supply zone links for that year (several rows per pair
--          when a zone serves several quartiers of one commune).
--
-- Only results that carry a legal limit (limitequal) or an indicator reference
-- (refqual) are kept: the rest (free chlorine, conductivity without a
-- reference, field notes ...) can neither fail nor appear on a card.

CREATE TABLE IF NOT EXISTS plv_raw (
    year INTEGER, cddept VARCHAR, cdreseau VARCHAR, insee_princ VARCHAR, commune_princ VARCHAR,
    cdreseauamont VARCHAR, nomreseauamont VARCHAR, pourcentdebit VARCHAR,
    referenceprel VARCHAR, dateprel DATE, conclusion VARCHAR,
    ugelib VARCHAR, distrlib VARCHAR, moalib VARCHAR,
    conf_bact VARCHAR, conf_chim VARCHAR, ref_bact VARCHAR, ref_chim VARCHAR);

CREATE TABLE IF NOT EXISTS result_raw (
    year INTEGER, referenceprel VARCHAR, param VARCHAR, cdparametre VARCHAR, name VARCHAR,
    insitu BOOLEAN, rq VARCHAR, unit VARCHAR, limitequal VARCHAR, refqual VARCHAR, value DOUBLE);

CREATE TABLE IF NOT EXISTS com_udi_raw (
    year INTEGER, insee VARCHAR, commune VARCHAR, quartier VARCHAR, cdreseau VARCHAR,
    nomreseau VARCHAR, debutalim VARCHAR);

INSERT INTO plv_raw
SELECT ${year}, cddept, cdreseau, inseecommuneprinc, nomcommuneprinc,
       nullif(cdreseauamont, ''), nullif(nomreseauamont, ''), nullif(pourcentdebit, ''),
       referenceprel, try_cast(dateprel AS DATE), conclusionprel,
       ugelib, distrlib, moalib,
       plvconformitebacterio, plvconformitechimique, plvconformitereferencebact, plvconformitereferencechim
FROM read_csv('${plv}', all_varchar = true, header = true, quote = '"');

INSERT INTO result_raw
SELECT ${year}, referenceprel, cdparametresiseeaux, cdparametre, libminparametre,
       insituana = 'T', rqana, cdunitereferencesiseeaux,
       nullif(trim(limitequal), ''), nullif(trim(refqual), ''), try_cast(valtraduite AS DOUBLE)
FROM read_csv('${result}', all_varchar = true, header = true, quote = '"')
WHERE nullif(trim(limitequal), '') IS NOT NULL OR nullif(trim(refqual), '') IS NOT NULL;

INSERT INTO com_udi_raw
SELECT ${year}, inseecommune, nomcommune, nullif(nullif(trim(quartier), '-'), ''), cdreseau, nomreseau, debutalim
FROM read_csv('${com_udi}', all_varchar = true, header = true, quote = '"');
