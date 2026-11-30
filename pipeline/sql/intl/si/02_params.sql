-- Slovenia: every parameter column in the MPV files, with its legal limit.
--
-- Limits are quoted from the Uredba o pitni vodi (Uradni list RS, št. 61/23; the
-- amendment 192/26 does not change Priloga 1), Priloga 1:
--   Del A  microbiological parameters  -> cls 'health'
--   Del B  chemical parameters         -> cls 'health'
--   Del C  indicator parameters        -> cls 'indicator'
--   anything without a numeric limit   -> cls 'info' (shown, never compared)
-- Transitional values: lead 10 µg/L and chromium 50 µg/L apply until 12 January 2036
-- (then 5 and 25). Article 37 applies the limits for bisphenol A, chlorate, chlorite,
-- haloacetic acids, microcystin-LR, PFAS and uranium from 1 January 2026 (valid_from).
-- "Skupno PFAS" in Slovenian law is the sum of the 20 PFAS of Priloga 3 (0.10 µg/L);
-- the Slovenian "Vsota PFAS" (0.50 µg/L) is the EU "PFAS Total" and is not measured.
-- Pesticides: 0.10 µg/L each (relevant metabolites included), 0.50 µg/L for the sum.
-- The files list the metabolites below (desethylatrazine, metolachlor ESA/OXA, BAM …)
-- with the 0.10 µg/L value in their limit row, and NLZOH's verdicts treat them so.
--
-- Units are fixed here, not read from the files: the unit row under the header is
-- shifted by one column in most years. check.py tests that values sit on these scales.
--
-- norm = lower-case name with "Â" mojibake, "(*)" and "*" removed and spaces collapsed.

CREATE OR REPLACE MACRO si_norm(s) AS
    trim(regexp_replace(replace(replace(replace(lower(s), 'â', ''), '(*)', ''), '*', ''), '\s+', ' ', 'g'));

CREATE OR REPLACE TABLE param AS
WITH p(norm, key, en, unit, lim, lim_lo, lim_text, cls, card, valid_from, prio) AS (VALUES
    -- Del A
    ('escherichia coli (e. coli)', 'ecoli', 'E. coli', 'per 100 mL', 0, NULL, '0 per 100 mL', 'health', 'bacteria', NULL, 1),
    ('enterokoki', 'enterococci', 'Enterococci', 'per 100 mL', 0, NULL, '0 per 100 mL', 'health', 'bacteria', NULL, 2),
    -- Del B
    ('svinec', 'lead', 'Lead', 'µg/L', 10, NULL, '10 µg/L until 2036, then 5 µg/L', 'health', 'lead', NULL, 1),
    ('arzen', 'arsenic', 'Arsenic', 'µg/L', 10, NULL, '10 µg/L', 'health', 'arsenic', NULL, 1),
    ('nitrat', 'nitrate', 'Nitrate', 'mg/L', 50, NULL, '50 mg/L', 'health', 'nitrate', NULL, 1),
    ('nitrit', 'nitrite', 'Nitrite', 'mg/L', 0.50, NULL, '0.50 mg/L', 'health', 'nitrate', NULL, 2),
    ('vsota nitrat/50+nitrit/3', 'nitrate_nitrite', 'Nitrate/50 + nitrite/3', '', 1, NULL, '1', 'health', 'nitrate', NULL, 3),
    ('skupno pfas', 'pfas20', 'Sum of 20 PFAS', 'µg/L', 0.10, NULL, '0.10 µg/L since 2026', 'health', 'pfas', DATE '2026-01-01', 1),
    ('trihalometani - vsota', 'thm', 'Trihalomethanes (sum)', 'µg/L', 100, NULL, '100 µg/L', 'health', 'byproducts', NULL, 1),
    ('halogenocetne kisline (haas)', 'haa', 'Haloacetic acids (sum of 5)', 'µg/L', 60, NULL, '60 µg/L since 2026', 'health', 'byproducts', DATE '2026-01-01', 2),
    ('bromat', 'bromate', 'Bromate', 'µg/L', 10, NULL, '10 µg/L', 'health', 'byproducts', NULL, 3),
    ('klorat', 'chlorate', 'Chlorate', 'mg/L', 0.25, NULL, '0.25 mg/L since 2026', 'health', 'byproducts', DATE '2026-01-01', 4),
    ('klorit', 'chlorite', 'Chlorite', 'mg/L', 0.25, NULL, '0.25 mg/L since 2026', 'health', 'byproducts', DATE '2026-01-01', 5),
    ('antimon', 'antimony', 'Antimony', 'µg/L', 10, NULL, '10 µg/L', 'health', 'metals', NULL, 5),
    ('bor', 'boron', 'Boron', 'mg/L', 1.5, NULL, '1.5 mg/L', 'health', 'metals', NULL, 5),
    ('kadmij', 'cadmium', 'Cadmium', 'µg/L', 5.0, NULL, '5.0 µg/L', 'health', 'metals', NULL, 5),
    ('krom', 'chromium', 'Chromium', 'µg/L', 50, NULL, '50 µg/L until 2036, then 25 µg/L', 'health', 'metals', NULL, 5),
    ('baker', 'copper', 'Copper', 'mg/L', 2.0, NULL, '2.0 mg/L', 'health', 'metals', NULL, 5),
    ('živo srebro', 'mercury', 'Mercury', 'µg/L', 1.0, NULL, '1.0 µg/L', 'health', 'metals', NULL, 5),
    ('nikelj', 'nickel', 'Nickel', 'µg/L', 20, NULL, '20 µg/L', 'health', 'metals', NULL, 5),
    ('selen', 'selenium', 'Selenium', 'µg/L', 20, NULL, '20 µg/L', 'health', 'metals', NULL, 5),
    ('uran', 'uranium', 'Uranium', 'µg/L', 30, NULL, '30 µg/L since 2026', 'health', 'metals', DATE '2026-01-01', 5),
    ('fluorid', 'fluoride', 'Fluoride', 'mg/L', 1.5, NULL, '1.5 mg/L', 'health', 'other', NULL, 1),
    ('benzen', 'benzene', 'Benzene', 'µg/L', 1.0, NULL, '1.0 µg/L', 'health', 'other', NULL, 5),
    ('benzo(a)piren', 'bap', 'Benzo(a)pyrene', 'µg/L', 0.010, NULL, '0.010 µg/L', 'health', 'other', NULL, 5),
    ('policiklični aromatski ogljikovodiki - vsota', 'pah', 'Polycyclic aromatic hydrocarbons (sum of 4)', 'µg/L', 0.10, NULL, '0.10 µg/L', 'health', 'other', NULL, 5),
    ('1,1,2,2-tetrakloroeten + 1,1,2-trikloroeten', 'pce_tce', 'Tetrachloroethene + trichloroethene', 'µg/L', 10, NULL, '10 µg/L', 'health', 'other', NULL, 5),
    ('bisfenol - a', 'bpa', 'Bisphenol A', 'µg/L', 2.5, NULL, '2.5 µg/L since 2026', 'health', 'other', DATE '2026-01-01', 5),
    ('pesticidi - vsota', 'pesticides_sum', 'Pesticides (sum)', 'µg/L', 0.50, NULL, '0.50 µg/L', 'health', 'pesticides', NULL, 1),
    -- Del C
    ('koliformne bakterije', 'coliforms', 'Coliform bacteria', 'per 100 mL', 0, NULL, '0 per 100 mL', 'indicator', 'coliforms', NULL, 1),
    ('clostridium perfringens (vključno s sporami)', 'clostridium', 'Clostridium perfringens (incl. spores)', 'per 100 mL', 0, NULL, '0 per 100 mL', 'indicator', 'coliforms', NULL, 2),
    ('število kolonij pri 36°c', 'colonies36', 'Colony count at 36 °C', 'per mL', 100, NULL, '100 per mL', 'indicator', 'coliforms', NULL, 3),
    ('število kolonij pri 37°c', 'colonies36', 'Colony count at 36 °C', 'per mL', 100, NULL, '100 per mL', 'indicator', 'coliforms', NULL, 3),
    ('aluminij', 'aluminium', 'Aluminium', 'µg/L', 200, NULL, '200 µg/L', 'indicator', 'indicators', NULL, 5),
    ('amonij', 'ammonium', 'Ammonium', 'mg/L', 0.50, NULL, '0.50 mg/L', 'indicator', 'indicators', NULL, 5),
    ('klorid', 'chloride', 'Chloride', 'mg/L', 250, NULL, '250 mg/L', 'indicator', 'indicators', NULL, 5),
    ('električna prevodnost pri 20 °c', 'conductivity', 'Electrical conductivity at 20 °C', 'µS/cm', 2500, NULL, '2,500 µS/cm', 'indicator', 'indicators', NULL, 5),
    ('ph vrednost', 'ph', 'pH', '', 9.5, 6.5, '6.5 to 9.5', 'indicator', 'indicators', NULL, 1),
    ('železo', 'iron', 'Iron', 'µg/L', 200, NULL, '200 µg/L', 'indicator', 'indicators', NULL, 2),
    ('mangan', 'manganese', 'Manganese', 'µg/L', 50, NULL, '50 µg/L', 'indicator', 'indicators', NULL, 3),
    ('sulfat', 'sulphate', 'Sulphate', 'mg/L', 250, NULL, '250 mg/L', 'indicator', 'indicators', NULL, 5),
    ('natrij', 'sodium', 'Sodium', 'mg/L', 200, NULL, '200 mg/L', 'indicator', 'indicators', NULL, 5),
    -- No numeric limit ("acceptable to consumers", "no abnormal change") or not regulated
    ('število kolonij pri 22°c', 'colonies22', 'Colony count at 22 °C', 'per mL', NULL, NULL, 'no abnormal change', 'info', 'coliforms', NULL, 4),
    ('motnost', 'turbidity', 'Turbidity', 'NTU', NULL, NULL, 'acceptable, no abnormal change', 'info', 'indicators', NULL, 4),
    ('barva', 'colour', 'Colour', 'm⁻¹', NULL, NULL, 'acceptable, no abnormal change', 'info', 'indicators', NULL, 6),
    ('celotni organski ogljik', 'toc', 'Total organic carbon', 'mg/L', NULL, NULL, 'no abnormal change', 'info', 'indicators', NULL, 6),
    ('okus', 'taste', 'Taste (code)', '', NULL, NULL, NULL, 'info', NULL, NULL, 9),
    ('vonj', 'odour', 'Odour (code)', '', NULL, NULL, NULL, 'info', NULL, NULL, 9),
    ('temperatura vode pri merjenju el. prevodnosti', 'temperature', 'Water temperature', '°C', NULL, NULL, NULL, 'info', NULL, NULL, 9),
    ('preostali prosti klor', 'free_chlorine', 'Free chlorine', 'mg/L', NULL, NULL, NULL, 'info', 'indicators', NULL, 7),
    ('preostali klordioksid', 'chlorine_dioxide', 'Chlorine dioxide', 'mg/L', NULL, NULL, NULL, 'info', NULL, NULL, 9),
    ('triklorometan', 'chloroform', 'Chloroform', 'µg/L', NULL, NULL, NULL, 'info', 'byproducts', NULL, 9),
    ('tribromometan', 'bromoform', 'Bromoform', 'µg/L', NULL, NULL, NULL, 'info', 'byproducts', NULL, 9),
    ('bromdiklorometan', 'bdcm', 'Bromodichloromethane', 'µg/L', NULL, NULL, NULL, 'info', 'byproducts', NULL, 9),
    ('dibromklorometan', 'dbcm', 'Dibromochloromethane', 'µg/L', NULL, NULL, NULL, 'info', 'byproducts', NULL, 9),
    ('trikloroocetna kislina', 'tcaa', 'Trichloroacetic acid', 'µg/L', NULL, NULL, NULL, 'info', 'byproducts', NULL, 9),
    ('dikloroocetna kislina', 'dcaa', 'Dichloroacetic acid', 'µg/L', NULL, NULL, NULL, 'info', 'byproducts', NULL, 9),
    ('dibromoocetna kislina', 'dbaa', 'Dibromoacetic acid', 'µg/L', NULL, NULL, NULL, 'info', 'byproducts', NULL, 9),
    ('monobromoocetna kislina', 'mbaa', 'Monobromoacetic acid', 'µg/L', NULL, NULL, NULL, 'info', 'byproducts', NULL, 9),
    ('monokloroocetna kislina', 'mcaa', 'Monochloroacetic acid', 'µg/L', NULL, NULL, NULL, 'info', 'byproducts', NULL, 9),
    ('1,1,2,2-tetrakloroeten', 'pce', 'Tetrachloroethene', 'µg/L', NULL, NULL, NULL, 'info', 'other', NULL, 9),
    ('1,1,2-trikloroeten', 'tce', 'Trichloroethene', 'µg/L', NULL, NULL, NULL, 'info', 'other', NULL, 9),
    ('1 metil-1h-benzotriazol', 'mbt1', '1-Methyl-1H-benzotriazole', 'µg/L', NULL, NULL, NULL, 'info', NULL, NULL, 9),
    ('1h-benzotriazol', 'bt', '1H-Benzotriazole', 'µg/L', NULL, NULL, NULL, 'info', NULL, NULL, 9),
    ('4-metil-1h-benzotriazol', 'mbt4', '4-Methyl-1H-benzotriazole', 'µg/L', NULL, NULL, NULL, 'info', NULL, NULL, 9),
    ('5-metil-1h-benzotriazol', 'mbt5', '5-Methyl-1H-benzotriazole', 'µg/L', NULL, NULL, NULL, 'info', NULL, NULL, 9),
    ('nonilfenol', 'nonylphenol', 'Nonylphenol', 'µg/L', NULL, NULL, NULL, 'info', NULL, NULL, 9),
    ('17-beta estradiol', 'estradiol', '17-beta-Estradiol', 'µg/L', NULL, NULL, NULL, 'info', NULL, NULL, 9),
    ('indeks mineralnih olj', 'mineral_oil', 'Mineral oil index', 'µg/L', NULL, NULL, NULL, 'info', NULL, NULL, 9),
    ('naftalen', 'naphthalene', 'Naphthalene', 'µg/L', NULL, NULL, NULL, 'info', NULL, NULL, 9),
    ('acenaftilen', 'acenaphthylene', 'Acenaphthylene', 'µg/L', NULL, NULL, NULL, 'info', NULL, NULL, 9),
    ('acenaften', 'acenaphthene', 'Acenaphthene', 'µg/L', NULL, NULL, NULL, 'info', NULL, NULL, 9),
    ('fluoren', 'fluorene', 'Fluorene', 'µg/L', NULL, NULL, NULL, 'info', NULL, NULL, 9),
    ('fenantren', 'phenanthrene', 'Phenanthrene', 'µg/L', NULL, NULL, NULL, 'info', NULL, NULL, 9),
    ('fluoranten', 'fluoranthene', 'Fluoranthene', 'µg/L', NULL, NULL, NULL, 'info', NULL, NULL, 9),
    ('piren', 'pyrene', 'Pyrene', 'µg/L', NULL, NULL, NULL, 'info', NULL, NULL, 9),
    ('benzo(a)antracen', 'baa', 'Benzo(a)anthracene', 'µg/L', NULL, NULL, NULL, 'info', NULL, NULL, 9),
    ('krizen', 'chrysene', 'Chrysene', 'µg/L', NULL, NULL, NULL, 'info', NULL, NULL, 9),
    ('benzo(b)fluoranten', 'bbf', 'Benzo(b)fluoranthene', 'µg/L', NULL, NULL, NULL, 'info', 'other', NULL, 9),
    ('benzo(k)fluoranten', 'bkf', 'Benzo(k)fluoranthene', 'µg/L', NULL, NULL, NULL, 'info', 'other', NULL, 9),
    ('benzo(ghi)perilen', 'bghip', 'Benzo(ghi)perylene', 'µg/L', NULL, NULL, NULL, 'info', 'other', NULL, 9),
    ('dibenzo(a,h)antracen', 'dbaha', 'Dibenzo(a,h)anthracene', 'µg/L', NULL, NULL, NULL, 'info', NULL, NULL, 9),
    ('indeno(1,2,3-cd)piren', 'ip', 'Indeno(1,2,3-cd)pyrene', 'µg/L', NULL, NULL, NULL, 'info', 'other', NULL, 9)
),
-- The 20 PFAS of Priloga 3, Del B, 2. No individual limit; PFOA and PFOS also before 2026.
pfas(norm, key, en) AS (VALUES
    ('perfluorobutanojska kislina', 'pfba', 'PFBA (perfluorobutanoic acid)'),
    ('perfluoropentanojska kislina', 'pfpea', 'PFPeA (perfluoropentanoic acid)'),
    ('perfluoroheksanojska kislina', 'pfhxa', 'PFHxA (perfluorohexanoic acid)'),
    ('perfluoroheptanojska kislina', 'pfhpa', 'PFHpA (perfluoroheptanoic acid)'),
    ('perfluorooktanojska kislina', 'pfoa', 'PFOA (perfluorooctanoic acid)'),
    ('perfluorononanojska kislina', 'pfna', 'PFNA (perfluorononanoic acid)'),
    ('perfluorodekanojska kislina', 'pfda', 'PFDA (perfluorodecanoic acid)'),
    ('perfluoroundekanojska kislina', 'pfunda', 'PFUnDA (perfluoroundecanoic acid)'),
    ('perfluorododekanojska kislina', 'pfdoda', 'PFDoDA (perfluorododecanoic acid)'),
    ('perfluorotridekanojska kislina', 'pftrda', 'PFTrDA (perfluorotridecanoic acid)'),
    ('perfluorobutan sulfonska kislina', 'pfbs', 'PFBS (perfluorobutanesulfonic acid)'),
    ('perfluoropentan sulfonska kislina', 'pfpes', 'PFPeS (perfluoropentanesulfonic acid)'),
    ('perfluoroheksan sulfonska kislina', 'pfhxs', 'PFHxS (perfluorohexanesulfonic acid)'),
    ('perfluoroheptan sulfonska kislina', 'pfhps', 'PFHpS (perfluoroheptanesulfonic acid)'),
    ('perfluorooktansulfonska kislina', 'pfos', 'PFOS (perfluorooctanesulfonic acid)'),
    ('perfluorononan sulfonska kislina', 'pfns', 'PFNS (perfluorononanesulfonic acid)'),
    ('perfluorodekan sulfonska kislina', 'pfds', 'PFDS (perfluorodecanesulfonic acid)'),
    ('perfluoroundekansulfonska kislina', 'pfunds', 'PFUnDS (perfluoroundecanesulfonic acid)'),
    ('perfluorododekan sulfonska kislina', 'pfdods', 'PFDoDS (perfluorododecanesulfonic acid)'),
    ('perfluorotridekan sulfonska kislina', 'pftrds', 'PFTrDS (perfluorotridecanesulfonic acid)')
),
-- Pesticides and relevant metabolites as named in the files: 0.10 µg/L each.
pest(norm, en) AS (VALUES
    ('2,4 - db', '2,4-DB'), ('2,4,5-t', '2,4,5-T'), ('2,4-d', '2,4-D'), ('2,4-dp', 'Dichlorprop (2,4-DP)'),
    ('2,6-diklorobenzamid', '2,6-Dichlorobenzamide (BAM)'), ('acetamiprid', 'Acetamiprid'), ('aklonifen', 'Aclonifen'),
    ('amidosulfuron', 'Amidosulfuron'), ('atrazin', 'Atrazine'), ('azoksistrobin', 'Azoxystrobin'),
    ('bentazon', 'Bentazone'), ('bifenoks', 'Bifenox'), ('boskalid', 'Boscalid'), ('bromacil', 'Bromacil'),
    ('cimoksanil', 'Cymoxanil'), ('cipermetrin', 'Cypermethrin'), ('ciprodinil', 'Cyprodinil'),
    ('deltametrin', 'Deltamethrin'), ('desetil-atrazin', 'Desethylatrazine'),
    ('desetil-terbutilazin', 'Desethylterbuthylazine'), ('desizopropil-atrazin', 'Desisopropylatrazine'),
    ('difenokonazol', 'Difenoconazole'), ('diflufenikan', 'Diflufenican'), ('dikamba', 'Dicamba'),
    ('dimetaklor', 'Dimethachlor'), ('dimetenamid', 'Dimethenamid'), ('dimetomorf', 'Dimethomorph'),
    ('diuron', 'Diuron'), ('fenheksamid', 'Fenhexamid'), ('fenpropidin', 'Fenpropidin'), ('fenuron', 'Fenuron'),
    ('fludioksonil', 'Fludioxonil'), ('flufenacet', 'Flufenacet'), ('fluopikolid', 'Fluopicolide'),
    ('fluroksipir', 'Fluroxypyr'), ('foramsulfuron', 'Foramsulfuron'), ('flutriafol', 'Flutriafol'), ('flutraifol', 'Flutriafol'), ('folpet', 'Folpet'),
    ('izoksaflutol', 'Isoxaflutole'), ('izoproturon', 'Isoproturon'), ('jodosulfuron', 'Iodosulfuron'),
    ('joksinil', 'Ioxynil'), ('kaptan', 'Captan'), ('karbendazim', 'Carbendazim'), ('klomazon', 'Clomazone'),
    ('klopiralid', 'Clopyralid'), ('klorantraniliprol', 'Chlorantraniliprole'), ('klorbromuron', 'Chlorbromuron'),
    ('klorfenvinfos', 'Chlorfenvinphos'), ('kloridazon', 'Chloridazon'), ('klorotalonil', 'Chlorothalonil'),
    ('klorpirifos-etil', 'Chlorpyrifos'), ('klorpirifos-metil', 'Chlorpyrifos-methyl'), ('klortoluron', 'Chlortoluron'),
    ('krezoksim-metil', 'Kresoxim-methyl'), ('kvonoksifen', 'Quinoxyfen'), ('lambda-cihalotrin', 'Lambda-cyhalothrin'),
    ('linuron', 'Linuron'), ('malation', 'Malathion'), ('mandipropamid', 'Mandipropamid'), ('mcpa', 'MCPA'),
    ('mcpb', 'MCPB'), ('mcpp', 'Mecoprop (MCPP)'), ('metaflumizon', 'Metaflumizone'), ('metalaksil', 'Metalaxyl'),
    ('metamitron', 'Metamitron'), ('metazaklor', 'Metazachlor'), ('metobromuron', 'Metobromuron'),
    ('metoksuron', 'Metoxuron'), ('metolaklor', 'Metolachlor'), ('metolaklor esa', 'Metolachlor ESA'),
    ('metolaklor oxa', 'Metolachlor OXA'), ('metribuzin', 'Metribuzin'), ('mezosulfuron', 'Mesosulfuron'),
    ('mezotrion', 'Mesotrione'), ('monolinuron', 'Monolinuron'), ('monuron', 'Monuron'),
    ('n,n-dietil-meta-toluamid', 'DEET (N,N-diethyl-meta-toluamide)'), ('napropamid', 'Napropamide'),
    ('nikosulfuron', 'Nicosulfuron'), ('pendimetalin', 'Pendimethalin'), ('penkonazol', 'Penconazole'),
    ('petoksamid', 'Pethoxamid'), ('pinoksaden', 'Pinoxaden'), ('piridat - m', 'Pyridate metabolite'),
    ('pirimikarb', 'Pirimicarb'), ('prometrin', 'Prometryn'), ('propazin', 'Propazine'),
    ('propikonazol', 'Propiconazole'), ('prosulfokarb', 'Prosulfocarb'), ('prosulfuron', 'Prosulfuron'),
    ('rimsulfuron', 'Rimsulfuron'), ('s - metolaklor', 'S-Metolachlor'), ('sebutilazin', 'Sebuthylazine'),
    ('simazin', 'Simazine'), ('tebukonazol', 'Tebuconazole'), ('tepraloksidim', 'Tepraloxydim'),
    ('terbutilazin', 'Terbuthylazine'), ('terbutrin', 'Terbutryn'), ('tetrakonazol', 'Tetraconazole'),
    ('tiakloprid', 'Thiacloprid'), ('tiametoksam', 'Thiamethoxam'), ('tiofanat-metil', 'Thiophanate-methyl'),
    ('tribenuron-metil', 'Tribenuron-methyl'), ('trifloksistrobin', 'Trifloxystrobin'),
    ('tritosulfuron', 'Tritosulfuron'), ('zoksamid', 'Zoxamide')
),
-- Pharmaceuticals and hormones measured in some earlier years: no limit in the decree.
pharma(norm, en) AS (VALUES
    ('atenolol', 'Atenolol'), ('azitromicin', 'Azithromycin'), ('bataksolol', 'Betaxolol'), ('bezafibrat', 'Bezafibrate'),
    ('dietilstilbestrol', 'Diethylstilbestrol'), ('diklofenak', 'Diclofenac'), ('eritromicin', 'Erythromycin'),
    ('estradiol', 'Estradiol'), ('estriol', 'Estriol'), ('estron', 'Estrone'), ('etinilestradiol', 'Ethinylestradiol'),
    ('fenofibrat', 'Fenofibrate'), ('fenoterol', 'Fenoterol'), ('gemfibrozil', 'Gemfibrozil'), ('ibuprofen', 'Ibuprofen'),
    ('indometacin', 'Indometacin'), ('karbamazepin', 'Carbamazepine'), ('ketoprofen', 'Ketoprofen'),
    ('klaritromicin', 'Clarithromycin'), ('klofibrna kislina', 'Clofibric acid'), ('kloramfenikol', 'Chloramphenicol'),
    ('klorotetraciklin', 'Chlortetracycline'), ('kodein', 'Codeine'), ('kofein', 'Caffeine'), ('metoprolol', 'Metoprolol'),
    ('naproksen', 'Naproxen'), ('oksitetraciklin', 'Oxytetracycline'), ('paracetamol', 'Paracetamol'),
    ('penicilin g', 'Penicillin G'), ('propifenazon', 'Propyphenazone'), ('propranolol', 'Propranolol'),
    ('salbutamol', 'Salbutamol'), ('salicilna kislina', 'Salicylic acid'), ('sotalol', 'Sotalol'),
    ('sulfadiazin', 'Sulfadiazine'), ('sulfadoksin', 'Sulfadoxine'), ('sulfamerazin', 'Sulfamerazine'),
    ('sulfametoksazol', 'Sulfamethoxazole'), ('sulfatiazol', 'Sulfathiazole'), ('tamoksifen', 'Tamoxifen'),
    ('terbutalin', 'Terbutaline'), ('teofilin', 'Theophylline'), ('testosteron', 'Testosterone'),
    ('tetraciklin', 'Tetracycline'), ('triklosan', 'Triclosan'), ('trimetoprim', 'Trimethoprim')
)
SELECT norm, key, en, unit, lim::DOUBLE AS lim, lim_lo::DOUBLE AS lim_lo, lim_text, cls, card,
       valid_from::DATE AS valid_from, prio
FROM p
UNION ALL
SELECT norm, key, en, 'µg/L', NULL, NULL, NULL, 'info', 'pfas', NULL, CASE key WHEN 'pfos' THEN 2 WHEN 'pfoa' THEN 3 ELSE 8 END
FROM pfas
UNION ALL
SELECT norm, 'pest_' || regexp_replace(norm, '[^a-z0-9]+', '_', 'g'), en, 'µg/L', 0.10, NULL, '0.10 µg/L', 'health', 'pesticides', NULL, 5
FROM pest
UNION ALL
SELECT norm, 'ph_' || regexp_replace(norm, '[^a-z0-9]+', '_', 'g'), en, 'µg/L', NULL, NULL, NULL, 'info', NULL, NULL, 9
FROM pharma;
