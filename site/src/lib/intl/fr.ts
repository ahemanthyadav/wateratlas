// France: types and wording for the /fr pages. The status level comes from the
// pipeline (pipeline/sql/intl/fr/04_zone_summary.sql); this file only words it.
import { plural } from '$lib/format';
import type { Tone, Verdict } from '$lib/status';

export type FrStatus = 'act' | 'watch' | 'ok' | 'unknown';
export type FrGroup = 'lead' | 'pfas' | 'nitrate' | 'arsenic' | 'bacteria' | 'pesticides' | 'byproducts' | 'other';

export interface FrSource {
	name: string; publisher: string; url: string; licence: string; licence_url: string;
	attribution: string; retrieved: string;
}

export interface FrMeta {
	country: 'fr'; name: string; built: string; data_through: string; window_start: string;
	unit: string; units: string; status_rule: string; sources: FrSource[];
	counts: { zones: number; zones_older?: number; communes: number; samples: number; results: number;
		status_act?: number; status_watch?: number; status_ok?: number; status_unknown?: number };
	regions: { code: string; name: string; zones: number; act?: number; watch?: number; ok?: number; unknown?: number }[];
	/** Parameters behind the most "act" zones: name, number of zones. */
	act_drivers: { name: string; zones: number }[];
}

/** One parameter group on a zone page. Missing keys mean null/false/0. */
export interface FrCard {
	grp: FrGroup;
	state: 'act' | 'watch' | 'ok';
	/** Samples in the window in which the group was tested. */
	n: number;
	/** Latest result of the headline parameter. */
	name?: string; value?: number; rq?: string; unit?: string; lim?: string; date?: string; over?: boolean;
	n_over?: number; last_over?: string; derog?: boolean; over_names?: string[];
}

export interface FrFailed {
	date: string; name: string; rq?: string; unit?: string; lim?: string; ref?: string;
	kind: 'limit' | 'reference'; derog?: boolean; open?: boolean; grp?: FrGroup;
}

export interface FrZone {
	id: string; name: string; dept?: string; dept_name?: string; region?: string; region_name?: string;
	operator?: string; owner?: string; uge?: string;
	n_samples?: number; first_sample?: string; last_sample?: string;
	n_communes?: number; links_year?: number;
	/** In the commune list of the latest year or the one before; otherwise probably merged or closed. */
	current?: boolean;
	n_open?: number; n_over_lim?: number; last_over_lim?: string; past_names?: string[];
	n_derog?: number; derog_names?: string[];
	n_flag_only?: number; last_flag_only?: string;
	n_ref?: number; n_ref_recent?: number; n_ref_micro?: number; micro_ref_names?: string[];
	last_ref?: string; ref_names?: string[];
	status: FrStatus;
	communes?: { code: string; name: string; pop?: number; quartiers?: string }[];
	cards?: FrCard[];
	open?: { name: string; rq?: string; unit?: string; lim?: string; date: string; grp?: FrGroup }[];
	failed?: FrFailed[];
}

export interface FrCommune {
	code: string; name: string; pop?: number; dept?: string; dept_name?: string;
	region?: string; region_name?: string; merged?: boolean;
	/** Current zones only; n_old = zones only in older lists. */
	n_zones: number; n_old?: number; n_act?: number; n_watch?: number; n_ok?: number; n_unknown?: number;
	last_sample?: string; worst: FrStatus;
	zones?: { id: string; name: string; status: FrStatus; current?: boolean; operator?: string; last?: string; quartiers?: string }[];
}

export interface FrSearchItem { id: string; name: string; kind: 'commune' | 'zone'; sub?: string }

export const FR_TITLE: Record<FrStatus, string> = {
	act: 'Needs attention',
	watch: 'Worth knowing',
	ok: 'No concerns on record',
	unknown: 'No recent tests'
};

export const FR_SHORT: Record<FrStatus, string> = {
	act: 'Needs attention',
	watch: 'Worth knowing',
	ok: 'No concerns',
	unknown: 'No recent tests'
};

/** Card titles, in English with the French term the ministry uses. */
export const GROUPS: Record<FrGroup, { label: string; fr: string }> = {
	lead: { label: 'Lead', fr: 'Plomb' },
	pfas: { label: 'PFAS (sum of 20)', fr: 'Somme de 20 PFAS' },
	nitrate: { label: 'Nitrate', fr: 'Nitrates' },
	arsenic: { label: 'Arsenic', fr: 'Arsenic' },
	bacteria: { label: 'E. coli and enterococci', fr: 'Bactéries' },
	pesticides: { label: 'Pesticides', fr: 'Pesticides et métabolites' },
	byproducts: { label: 'Disinfection by-products', fr: 'Sous-produits de désinfection' },
	other: { label: 'Other health-based limits', fr: 'Autres limites de qualité' }
};

export const GROUP_ORDER: FrGroup[] = ['lead', 'pfas', 'nitrate', 'arsenic', 'bacteria', 'pesticides', 'byproducts', 'other'];

// English names for the parameters seen most often; others keep their French name.
const EN: Record<string, string> = {
	'Plomb': 'Lead',
	'Plomb dissous': 'Lead (dissolved)',
	'Nitrates (en NO3)': 'Nitrate',
	'Nitrites (en NO2)': 'Nitrite',
	'Nitrates/50 + Nitrites/3': 'Nitrate/50 + nitrite/3',
	'Arsenic': 'Arsenic',
	'Escherichia coli /100ml - MF': 'E. coli',
	'Escherichia Coli (NPP/100mL)': 'E. coli',
	'Entérocoques /100ml-MS': 'Enterococci',
	'Total des pesticides analysés': 'Total pesticides',
	'Somme de 20 substances perfluoroalkylées (PFAS)': 'Sum of 20 PFAS',
	'Trihalométhanes (4 substances)': 'Trihalomethanes (4)',
	'Chloroforme': 'Chloroform',
	'Chlorate': 'Chlorate',
	'Chlorates en cas de traitement pouvant en générer': 'Chlorate',
	'Chlorite en  mg/L': 'Chlorite',
	'Bromates': 'Bromate',
	'Acides haloacétiques': 'Haloacetic acids',
	'Chlorure de vinyl monomère': 'Vinyl chloride',
	'Turbidité néphélométrique NFU': 'Turbidity',
	'Bactéries coliformes /100ml-MS': 'Coliform bacteria',
	'Bact. et spores sulfito-rédu./100ml': 'Sulfite-reducing bacteria and spores',
	'Conductivité à 25°C': 'Conductivity',
	'Conductivité à 20°C': 'Conductivity',
	'Equilibre calcocarbonique 0/1/2/3/4': 'Calcium-carbonate balance',
	"Température de l'eau": 'Water temperature',
	'pH': 'pH',
	'Carbone organique total': 'Total organic carbon',
	'Fer total': 'Iron',
	'Aluminium total µg/l': 'Aluminium',
	'Activité Radon 222': 'Radon-222',
	'Manganèse total': 'Manganese',
	'Ammonium (en NH4)': 'Ammonium',
	'Sulfates': 'Sulphate',
	'Chlorures': 'Chloride',
	'Coloration': 'Colour',
	'Fluorures mg/L': 'Fluoride',
	'Nickel': 'Nickel',
	'Cuivre': 'Copper',
	'Baryum': 'Barium',
	'Uranium en µg/l': 'Uranium',
	'Antimoine': 'Antimony',
	'Sélénium': 'Selenium',
	'Benzo(a)pyrène *': 'Benzo(a)pyrene'
};

/** "Lead (Plomb)"; pesticide names are left in French (most are the same in English). */
export function pname(fr: string | undefined): string {
	if (!fr) return '';
	const en = EN[fr];
	return !en ? fr : en.toLowerCase() === fr.toLowerCase() ? en : `${en} (${fr})`;
}

export const pnameEn = (fr: string | undefined): string => (fr ? (EN[fr] ?? fr) : '');

/** Units as written in the files, tidied for reading. */
export function unit(u: string | undefined): string {
	if (!u || u === 'SANS OBJET') return '';
	return u.replace('n/(100mL)', 'per 100 mL').replace('NPP/100mL', 'MPN per 100 mL');
}

/** The ministry's limit text, "<=10 µg/L" -> "10 µg/L or less". */
const dot = (s: string): string => s.replace(/(\d),(\d)/g, '$1.$2');

export function limit(raw: string | undefined): string {
	if (!raw) return '';
	const s = dot(raw);
	const u = (x: string) => unit(x.trim());
	const both = s.match(/^>=\s*([\d.,-]+)\s*et\s*<=\s*([\d.,-]+)\s*(.*)$/);
	if (both) return `between ${both[1]} and ${both[2]}${u(both[3]) ? ' ' + u(both[3]) : ''}`;
	const hi = s.match(/^<=\s*([\d.,-]+)\s*(.*)$/);
	if (hi) return hi[1] === '0' ? `none detected${u(hi[2]) ? ` (${u(hi[2])})` : ''}` : `${hi[1]} ${u(hi[2])} or less`.replace('  ', ' ');
	return s;
}

/** A result as the lab reported it ("<2", "13", "Eau agressive"), with its unit. */
export function result(rq: string | undefined, u: string | undefined): string {
	if (rq == null || rq === '') return '–';
	if (/^(<SEUIL|N\.D\.|ND)$/i.test(rq.trim())) return 'not detected';
	rq = dot(rq);
	const un = unit(u);
	return /^[<>]?\s*[\d.,]+$/.test(rq.trim()) && un ? `${rq} ${un}` : rq;
}

export const date = (d: string | null | undefined): string =>
	d ? new Date(d + 'T00:00:00').toLocaleDateString('en-GB', { year: 'numeric', month: 'short', day: 'numeric' }) : '';

const list = (xs: string[] | undefined, max = 4): string => {
	const u = [...new Set((xs ?? []).map(pnameEn))];
	return u.slice(0, max).join(', ') + (u.length > max ? ` and ${u.length - max} more` : '');
};

/** The bottom line for a supply zone. */
export function frVerdict(z: FrZone, sinceYear: string): Verdict {
	const level: Tone = z.status;
	const reasons: string[] = [];
	const gaps: string[] = [];

	const open = z.open ?? [];
	for (const o of open.slice(0, 4)) {
		reasons.push(
			`${pnameEn(o.name)}: the latest result, ${result(o.rq, o.unit)} on ${date(o.date)}, is above the legal limit (${limit(o.lim)}). No passing result since.` +
				(o.grp === 'lead' ? ' Lead at the tap usually comes from a building’s own pipes, so one sample describes one tap.' : '')
		);
	}
	if (open.length > 4) reasons.push(`Also over the limit on the latest test: ${list(open.slice(4).map((o) => o.name), 6)}.`);
	if (z.n_over_lim && (z.past_names?.length ?? 0) > 0) {
		reasons.push(`Over a health-based limit earlier in the period (${list(z.past_names)}); later results of the same parameter passed.`);
	} else if (z.n_over_lim && !z.n_open) {
		reasons.push(`Over a health-based limit ${z.n_over_lim} ${plural(z.n_over_lim, 'time')} since ${sinceYear}; later results passed.`);
	}
	if (z.n_derog) reasons.push(`Over a limit under a temporary official exemption (dérogation): ${list(z.derog_names)}.`);
	if (z.n_flag_only) reasons.push(`The health agency marked ${z.n_flag_only} ${plural(z.n_flag_only, 'sample')} as not meeting the limits, but the failing result is not in the published file.`);
	if (z.n_ref_micro) reasons.push(`Indicator bacteria (${list(z.micro_ref_names)}) were found ${z.n_ref_micro} ${plural(z.n_ref_micro, 'time')} in the last 12 months. They signal that the treatment or network may let germs through; they are not themselves a health limit.`);
	if (level === 'ok') reasons.push(`Tested ${z.n_samples ?? 0} times since ${sinceYear}; every health-based result met its limit.`);
	if (level === 'unknown') reasons.push(`No official sample since ${sinceYear} is in the published data.`);

	const tested = new Set((z.cards ?? []).map((c) => c.grp));
	if (!tested.has('lead')) gaps.push(`no lead result since ${sinceYear}`);
	if (!tested.has('pfas')) gaps.push(`no PFAS result since ${sinceYear}`);
	if (!tested.has('pesticides')) gaps.push(`no pesticide result since ${sinceYear}`);

	const summary =
		level === 'act'
			? 'The most recent official test of at least one health-based parameter was over its legal limit. This is a test result, not a legal violation: the regional health agency (ARS) decides whether the water may still be drunk, so check its notices and your town hall’s.'
			: level === 'watch'
				? 'Official tests found something in the last few years. Later tests passed, or it was a warning sign rather than a health limit. It is not necessarily a problem today; the details are below.'
				: level === 'ok'
					? 'Nothing in the official test results points to a problem. That reflects what was tested, not a guarantee about your own tap.'
					: 'There are no recent official test results for this zone. That is not the same as clean water.';
	return { level, title: FR_TITLE[z.status], summary, reasons, gaps };
}

/** One sentence per card. */
export function cardLine(c: FrCard, sinceYear: string): string {
	if (c.state === 'act') return `The latest result is over the limit and nothing has passed since.`;
	if (c.state === 'watch') {
		if (c.derog && !c.n_over) return 'Over the limit under a temporary official exemption (dérogation).';
		return `Over the limit ${c.n_over} ${plural(c.n_over ?? 0, 'time')} since ${sinceYear}${c.last_over ? `, last on ${date(c.last_over)}` : ''}; later results passed.`;
	}
	return `Tested in ${c.n} ${plural(c.n, 'sample')} since ${sinceYear}; all met the limit.`;
}

// Regional health agency (ARS) home pages, by INSEE region code.
const ARS: Record<string, string> = {
	'11': 'iledefrance', '24': 'centre-val-de-loire', '27': 'bourgogne-franche-comte', '28': 'normandie',
	'32': 'hauts-de-france', '44': 'grand-est', '52': 'pays-de-la-loire', '53': 'bretagne',
	'75': 'nouvelle-aquitaine', '76': 'occitanie', '84': 'auvergne-rhone-alpes', '93': 'paca', '94': 'corse',
	'01': 'guadeloupe', '02': 'martinique', '03': 'guyane', '04': 'lareunion', '06': 'mayotte'
};
export const arsUrl = (region: string | undefined): string =>
	region && ARS[region] ? `https://www.${ARS[region]}.ars.sante.fr/` : 'https://www.ars.sante.fr/';

/** The ministry's results search, opened on the region (pick the département and commune there). */
export const ministryUrl = (region: string | undefined): string =>
	`https://orobnat.sante.gouv.fr/orobnat/afficherPage.do?methode=menu&usd=AEP${region ? `&idRegion=${region}` : ''}`;

export const MINISTRY_WATER = 'https://sante.gouv.fr/sante-et-environnement/eaux/eau';

/** Zone names are upper case in the files. */
export const zoneName = (s: string): string =>
	s.toLowerCase().replace(/(^|[\s\-/('’.])(\p{L})/gu, (_m, a: string, b: string) => a + b.toUpperCase());
