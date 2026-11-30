// Plain-language explainers. Limits and health effects follow EPA's National
// Primary Drinking Water Regulations table; household advice follows EPA and
// CDC consumer guidance. Keep the wording cautious: these pages describe what
// a limit protects against, not what will happen to any one person.

export type Boil = 'helps' | 'no' | 'worse';

export interface Contaminant {
	slug: string;
	name: string;
	short: string;          // one line for lists
	what: string;
	where: string;
	health: string;
	limit: string;
	boil: Boil;
	doNow: string[];
	filters: string;
	codes: string[];        // SDWIS contaminant / rule codes that link here
	more: { label: string; url: string };
}

const EPA_TABLE = {
	label: 'EPA: National Primary Drinking Water Regulations',
	url: 'https://www.epa.gov/ground-water-and-drinking-water/national-primary-drinking-water-regulations'
};

export const BOIL_TEXT: Record<Boil, string> = {
	helps: 'Boiling kills the germs this rule is about. Follow any boil-water notice from your utility exactly.',
	no: 'Boiling does not remove it.',
	worse: 'Do not boil to treat this. Boiling does not remove it and, as water evaporates, concentrates it.'
};

export const CONTAMINANTS: Contaminant[] = [
	{
		slug: 'lead',
		name: 'Lead',
		short: 'A toxic metal that gets into water from old pipes and plumbing, not from the source.',
		what: 'A toxic metal. Water almost never leaves the treatment plant with lead in it; it picks lead up on the way to the tap.',
		where: 'Lead service lines (the pipe from the street main to the house, common in homes built before the mid-1980s), lead solder, and older brass fixtures. Two homes on the same street can have very different results.',
		health: 'There is no known safe level. In children, even low exposure is linked to lower IQ, learning and behaviour problems. In adults, long-term exposure is linked to high blood pressure and kidney problems. Pregnant women and young children are most at risk.',
		limit: 'EPA sets an "action level" of 15 parts per billion: the utility must act when more than 10% of sampled homes exceed it. It is a trigger for the utility, not a line between safe and unsafe; the health goal is zero. Under a 2024 rule the action level drops to 10 parts per billion on 1 November 2027.',
		boil: 'worse',
		doNow: [
			'Ask your utility whether your address has a lead service line; utilities had to compile inventories in 2024.',
			'Get your own tap tested. Many utilities and health departments offer free or low-cost tests.',
			'Run the cold tap for a few minutes when water has sat for hours, and use only cold water for drinking, cooking and baby formula.',
			'Use a filter certified for lead (see below) until the source is fixed.'
		],
		filters: 'EPA advises a filter certified to NSF/ANSI Standard 53 with a specific lead-reduction claim, ideally also certified to Standard 42 for particulate reduction (Class I). Many pitcher and faucet-mount models qualify.',
		codes: ['5000', '5200', '1030', 'PB90'],
		more: { label: 'EPA: Basic information about lead in drinking water', url: 'https://www.epa.gov/ground-water-and-drinking-water/basic-information-about-lead-drinking-water' }
	},
	{
		slug: 'pfas',
		name: 'PFAS (PFOA, PFOS and related "forever chemicals")',
		short: 'Long-lasting industrial chemicals found at low levels in many water supplies.',
		what: 'A large family of man-made chemicals that resist heat, oil and water, and break down extremely slowly. PFOA and PFOS are the two most studied.',
		where: 'Firefighting foam used at airports and military bases, factories that made or used PFAS, landfills, and wastewater. They move easily through groundwater.',
		health: 'Long-term exposure to PFAS is linked to higher cholesterol, a weaker response to vaccines, lower birth weight, and some cancers. EPA associates PFOA with kidney and testicular cancer and PFOS with liver cancer.',
		limit: 'In 2024 EPA set enforceable limits of 4 parts per trillion each for PFOA and PFOS, and 10 parts per trillion each for PFHxS, PFNA and HFPO-DA (GenX), judged on a running annual average. Utilities must comply by 2029, so a result above a limit shown on this site is a finding, not a violation. In May 2026 EPA proposed extending the PFOA/PFOS deadline to 2031 and withdrawing the limits for the other three; those changes are not final.',
		boil: 'worse',
		doNow: [
			'Check whether your utility was tested: the national round covered systems serving 3,300 people or more and a sample of 800 smaller ones.',
			'Ask your utility what it plans to do; many are installing treatment.',
			'A certified home filter (see below) reduces PFAS in the meantime.'
		],
		filters: 'EPA points to filters certified under NSF/ANSI 53 for PFAS reduction (activated carbon) or NSF/ANSI 58 (reverse osmosis). It also cautions that current certifications do not yet guarantee removal down to the new 4 ppt limits, so a certified filter reduces PFAS without promising a result below the limit.',
		codes: ['PFOA', 'PFOS', 'PFAS'],
		more: { label: 'EPA: PFAS in drinking water', url: 'https://www.epa.gov/sdwa/and-polyfluoroalkyl-substances-pfas' }
	},
	{
		slug: 'disinfection-byproducts',
		name: 'Disinfection byproducts (TTHM and HAA5)',
		short: 'Chemicals that form when chlorine reacts with natural matter in the water.',
		what: 'Total trihalomethanes (TTHM) and haloacetic acids (HAA5) form when the chlorine used to kill germs reacts with leaves, soil and other organic matter in the source water.',
		where: 'Mostly systems that use rivers, lakes or reservoirs, especially in warm months and at the far ends of the pipe network where water has sat longest.',
		health: 'Drinking water above the limit over many years may increase cancer risk; TTHM is also linked to liver, kidney and central nervous system problems. Disinfection itself prevents far more immediate illness, so the answer is better treatment, not less disinfection.',
		limit: '80 parts per billion for TTHM and 60 parts per billion for HAA5, as a running annual average at each sampling site.',
		boil: 'no',
		doNow: [
			'A violation here reflects a year-long average, not an emergency; the water remains protected against germs.',
			'Read the notice from your utility: it must say what it is doing and by when.',
			'An activated-carbon filter reduces these if you want to lower exposure meanwhile.'
		],
		filters: 'Activated carbon certified under NSF/ANSI 53 for trihalomethanes / VOC reduction. Reverse osmosis units with a carbon stage also work.',
		codes: ['2950', '2456', '0400', '0600', '2920'],
		more: EPA_TABLE
	},
	{
		slug: 'arsenic',
		name: 'Arsenic',
		short: 'A naturally occurring element in some groundwater.',
		what: 'A toxic element with no taste, colour or smell in water.',
		where: 'Mostly natural: it dissolves out of certain rock formations into groundwater, particularly in parts of the West, Midwest and New England. Some comes from past mining and agriculture.',
		health: 'Years of exposure above the limit are linked to skin damage, circulatory problems, and a higher risk of several cancers.',
		limit: '10 parts per billion.',
		boil: 'worse',
		doNow: [
			'Use bottled water or a certified filter for drinking and cooking until your utility is back under the limit. Washing and bathing are not a concern.',
			'If you are on a private well in an arsenic-prone area, have it tested; wells are not covered by any of the data on this site.'
		],
		filters: 'Reverse osmosis certified to NSF/ANSI 58 for arsenic, or other units certified to NSF/ANSI 53 for arsenic. Ordinary carbon pitchers do not remove it.',
		codes: ['1005'],
		more: EPA_TABLE
	},
	{
		slug: 'nitrate',
		name: 'Nitrate and nitrite',
		short: 'Fertiliser and waste runoff; an acute risk for infants.',
		what: 'Nitrogen compounds that dissolve readily in water.',
		where: 'Fertiliser, livestock manure, septic systems and wastewater. Most common in farming areas and in shallow groundwater.',
		health: 'Infants under six months who drink water (or formula made with it) above the limit can become seriously ill with "blue baby syndrome", which reduces the blood\'s ability to carry oxygen. This can develop over days, not years.',
		limit: '10 milligrams per litre for nitrate and 1 milligram per litre for nitrite (both measured as nitrogen).',
		boil: 'worse',
		doNow: [
			'Do not give the water to infants under six months or use it for formula while a nitrate violation is in effect. Use bottled water.',
			'Pregnant women should also use another source.',
			'Follow your utility\'s notice; nitrate violations require prompt public notification.'
		],
		filters: 'Reverse osmosis certified to NSF/ANSI 58 for nitrate, distillation, or ion exchange. Carbon filters do not remove nitrate.',
		codes: ['1040', '1038', '1041'],
		more: EPA_TABLE
	},
	{
		slug: 'coliform',
		name: 'Coliform bacteria and E. coli',
		short: 'Indicators that germs may be getting into the water.',
		what: 'Total coliforms are common bacteria that are mostly harmless themselves but signal that contamination has a pathway into the system. E. coli specifically indicates faecal contamination.',
		where: 'Breaks or pressure losses in pipes, inadequate disinfection, or contamination at a well or storage tank.',
		health: 'E. coli and the germs that travel with it can cause diarrhoea, cramps, nausea and headaches. Infants, older people and people with weak immune systems are most at risk.',
		limit: 'Utilities must investigate and fix the cause when coliforms show up repeatedly ("Level 1" and "Level 2" assessments); failing to do so is a violation. An E. coli limit violation requires public notice within 24 hours.',
		boil: 'helps',
		doNow: [
			'If your utility issues a boil-water notice, bring water to a rolling boil for at least one minute (three minutes above 5,000 feet) before drinking, cooking, brushing teeth or making ice.',
			'An "assessment" violation means the utility did not complete or fix what a required investigation found; ask what was found.'
		],
		filters: 'Most home filters are not certified to remove bacteria. Boiling, or bottled water, is the reliable short-term answer.',
		codes: ['8000', '3100', '3014', '3013'],
		more: EPA_TABLE
	},
	{
		slug: 'radionuclides',
		name: 'Radium, uranium and alpha particles',
		short: 'Naturally occurring radioactive elements in some groundwater.',
		what: 'Radioactive elements that occur naturally in certain rock and dissolve into groundwater.',
		where: 'Deep aquifers in particular regions, including parts of the upper Midwest, Texas and the Mid-Atlantic.',
		health: 'Drinking water above the limit over many years increases cancer risk. Uranium can also damage the kidneys.',
		limit: 'Combined radium-226 and -228: 5 picocuries per litre. Alpha particles ("gross alpha"): 15 picocuries per litre. Uranium: 30 micrograms per litre.',
		boil: 'worse',
		doNow: [
			'The risk comes from long-term exposure; a violation is not an emergency, but it should be fixed.',
			'Ask your utility for its compliance schedule, which the public notice must describe.'
		],
		filters: 'Reverse osmosis (NSF/ANSI 58) or ion exchange, certified for the specific radionuclide.',
		codes: ['4010', '4000', '4006', '4020', '4030'],
		more: EPA_TABLE
	},
	{
		slug: 'fluoride',
		name: 'Fluoride',
		short: 'Added in small amounts for dental health; too much occurs naturally in some wells.',
		what: 'A mineral. Many utilities add a small amount to prevent tooth decay; violations concern naturally high levels, far above what is added.',
		where: 'Natural deposits in some groundwater.',
		health: 'Many years above the limit can cause bone disease (pain and tenderness of the bones). Children exposed to levels above 2 milligrams per litre may develop mottled or discoloured teeth.',
		limit: '4 milligrams per litre, with a secondary (non-enforceable) guideline of 2 milligrams per litre.',
		boil: 'worse',
		doNow: [
			'Children under nine should use another source for drinking while levels are above 2 milligrams per litre.',
			'Tell your dentist; they may advise against fluoride supplements.'
		],
		filters: 'Reverse osmosis (NSF/ANSI 58) or distillation. Carbon filters do not remove fluoride.',
		codes: ['1025'],
		more: EPA_TABLE
	},
	{
		slug: 'surface-water-treatment',
		name: 'Surface water treatment and turbidity',
		short: 'Filtration and disinfection rules that keep parasites and viruses out.',
		what: 'Rules, not a single contaminant. Systems using rivers, lakes or reservoirs must filter and disinfect well enough to control parasites such as Cryptosporidium and Giardia, Legionella bacteria, and viruses. Turbidity (cloudiness) is how filter performance is tracked.',
		where: 'Any system whose source is surface water, or groundwater directly influenced by it.',
		health: 'Turbidity has no health effect itself, but cloudy water can shield germs from disinfection. The germs these rules target cause diarrhoea, cramps, nausea and headaches, and can be severe for people with weak immune systems.',
		limit: 'A "treatment technique": the utility must operate its filters and disinfection within set performance limits, rather than meet a number at the tap.',
		boil: 'helps',
		doNow: [
			'Follow any boil-water or do-not-drink notice exactly.',
			'People with severely weakened immune systems should ask their doctor about drinking-water precautions in general.'
		],
		filters: 'Filters certified to NSF/ANSI 53 for cyst reduction, or reverse osmosis, remove Cryptosporidium and Giardia. Boiling is the reliable response to a notice.',
		codes: ['0200', '0300', '0500', '0800', '0100'],
		more: EPA_TABLE
	},
	{
		slug: 'groundwater-rule',
		name: 'Groundwater rule',
		short: 'Requires well-based systems to fix defects that could let germs in.',
		what: 'A rule, not a contaminant. When an inspection finds a significant defect at a groundwater system (a cracked well cap, a failing tank, missing disinfection) the utility must correct it on a schedule.',
		where: 'Systems that use wells.',
		health: 'The rule guards against viruses and bacteria from faecal contamination, which cause stomach illness. A violation means a known weakness was not fixed on time; it does not by itself mean germs were found.',
		limit: 'A "treatment technique": a system with a significant deficiency, or faecal contamination in its source water, must take corrective action, which can include treatment that removes or inactivates 99.99% of viruses.',
		boil: 'helps',
		doNow: [
			'Ask the utility what the deficiency is and when it will be corrected.',
			'Follow any boil-water notice.'
		],
		filters: 'Not usually a filter question. If germs are confirmed, boil or use bottled water.',
		codes: ['0700'],
		more: EPA_TABLE
	},
	{
		slug: 'copper',
		name: 'Copper',
		short: 'Leaches from household copper pipes when water is corrosive.',
		what: 'A metal used in most household plumbing. Small amounts are an essential nutrient; large amounts are not.',
		where: 'Copper pipes and brass fixtures, when the water is corrosive enough to dissolve them.',
		health: 'Short-term exposure above the action level can cause stomach upset. Long-term exposure can cause liver or kidney damage. People with Wilson\'s disease are especially sensitive.',
		limit: 'An action level of 1.3 milligrams per litre at the 90th-percentile home.',
		boil: 'worse',
		doNow: ['Run the cold tap briefly after water has sat in the pipes, and use cold water for drinking and cooking.'],
		filters: 'Reverse osmosis (NSF/ANSI 58), or filters certified to NSF/ANSI 53 for copper.',
		codes: ['1022', 'CU90'],
		more: EPA_TABLE
	}
];

const BY_CODE = new Map<string, Contaminant>();
for (const c of CONTAMINANTS) for (const code of c.codes) BY_CODE.set(code, c);

export const explainerFor = (code: string | undefined): Contaminant | undefined =>
	code ? BY_CODE.get(code) : undefined;

export const bySlug = (slug: string): Contaminant | undefined =>
	CONTAMINANTS.find((c) => c.slug === slug);
