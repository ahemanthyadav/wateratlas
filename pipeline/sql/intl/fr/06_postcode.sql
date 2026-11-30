-- postcode: code postal -> commune pages, for the search box only.
--
-- Source: La Poste, "Base officielle des codes postaux" (Licence Ouverte 2.0),
-- one row per (INSEE commune, postcode, lieu-dit or commune déléguée). A
-- postcode usually covers several communes and a large commune can have
-- several postcodes; we keep each distinct (postcode, commune page) pair.
--
-- Each pair points at a commune page (commune_summary), in three ways:
--   1. the INSEE code itself has a page (almost every row);
--   2. Paris, Lyon and Marseille: La Poste uses the arrondissement codes
--      (751xx, 6938x, 132xx); the page is the whole commune, and the note
--      names the arrondissement(s);
--   3. a commune nouvelle whose supply zones are still linked under the codes
--      of its former communes (communes déléguées): every former commune of it
--      that has a page.
-- Postcodes of the overseas collectivities (Polynesia, New Caledonia, Wallis,
-- Saint-Pierre, 98xxx/975xx), Monaco and a few uninhabited or unlinked
-- communes have no page and are left out. CEDEX codes are not in the source.
-- Order within a postcode: INSEE legal population, largest first; former
-- communes (no population) last.

CREATE TABLE postcode_raw AS
SELECT DISTINCT insee, cp
FROM read_csv('${postcodes}', delim = ';', header = true, encoding = 'latin-1', all_varchar = true,
              names = ['insee', 'lp_name', 'cp', 'acheminement', 'ligne5'])
WHERE regexp_full_match(cp, '\d{5}');

CREATE TABLE postcode AS
WITH del AS (SELECT DISTINCT ON (code) code, chefLieu AS chef FROM read_json('${deleguees}') ORDER BY code, chef),
t AS (
    SELECT p.cp, cs.code, NULL AS arr FROM postcode_raw p JOIN commune_summary cs ON cs.code = p.insee
    UNION ALL
    SELECT p.cp, cs.code, CAST(right(p.insee, CASE WHEN p.insee LIKE '6938%' THEN 1 ELSE 2 END) AS INT) AS arr
    FROM postcode_raw p
    JOIN commune_summary cs ON cs.code = CASE WHEN p.insee LIKE '751%' THEN '75056'
                                              WHEN p.insee LIKE '6938%' THEN '69123'
                                              WHEN p.insee LIKE '132%' THEN '13055' END
    WHERE regexp_full_match(p.insee, '751(0[1-9]|1[0-9]|20)|6938[1-9]|132(0[1-9]|1[0-6])')
    UNION ALL
    SELECT p.cp, cs.code, NULL AS arr
    FROM postcode_raw p
    JOIN del ON del.chef = p.insee
    JOIN commune_summary cs ON cs.code = del.code
    WHERE p.insee NOT IN (SELECT code FROM commune_summary)
)
SELECT t.cp, t.code, cs.name, cs.pop,
       CASE WHEN count(arr) > 0 THEN
                array_to_string(list_transform(list_sort(list_distinct(list(arr) FILTER (arr IS NOT NULL))),
                                               lambda x: CASE WHEN x = 1 THEN '1er' ELSE x || 'e' END), ', ')
                || ' arrondissement'
            WHEN cs.merged THEN 'former commune' || coalesce(', now part of ' || chef.name, '') END AS note,
       row_number() OVER (PARTITION BY t.cp ORDER BY cs.pop DESC NULLS LAST, cs.name, t.code) AS rank
FROM t
JOIN commune_summary cs ON cs.code = t.code
LEFT JOIN del ON del.code = t.code AND cs.merged
LEFT JOIN commune_ref chef ON chef.code = del.chef
GROUP BY t.cp, t.code, cs.name, cs.pop, cs.merged, chef.name;
