// Slovenia: types and wording for the /si pages. The status level comes from the
// pipeline (pipeline/sql/intl/si/04_zone_summary.sql); this file only words it.
import { plural } from '$lib/format';
import type { Tone, Verdict } from '$lib/status';

export type SiStatus = 'act' | 'watch' | 'ok' | 'unknown';
export type SiCardKey =
	| 'bacteria' | 'lead' | 'pfas' | 'nitrate' | 'arsenic' | 'pesticides' | 'byproducts' | 'metals' | 'other' | 'coliforms';

export interface SiSource {
	name: string; publisher: string; url: string; licence: string; licence_url: string;
	attribution: string; retrieved: string;
}

export interface SiMeta {
	country: 'si'; name: string; built: string; data_through: string; window_start: string; recent_start: string;
	unit: string; units: string; status_rule: string; sources: SiSource[];
	files: { year: number; heading?: string; url: string; vintage: string; fetched: string }[];
	counts: {
		zones: number; zones_tested: number; zones_renumbered?: number; zones_no_point?: number;
		samples: number; results: number; samples_nesk?: number; users_tested?: number;
		status_act?: number; status_watch?: number; status_ok?: number; status_unknown?: number;
		users_act?: number; users_watch?: number; users_ok?: number;
	};
	regions: { code: string; name: string; zones: number; act?: number; watch?: number; ok?: number; unknown?: number }[];
	act_drivers: { name: string; zones: number }[];
}

/** One parameter group on a zone page. Missing keys mean null/false/0. */
export interface SiCard {
	card: SiCardKey;
	/** 'info': measured, but no limit applied to these results (e.g. PFAS before 2026). */
	state: 'act' | 'watch' | 'ok' | 'info';
	n: number; n_params: number; n_over?: number; n_accepted?: number; n_over_recent?: number;
	last_over?: string; over_names?: string[];
	/** Headline parameter and its latest result. q: '<' (below the lab's reporting limit) or '>'. */
	name: string; q?: '<' | '>'; value?: number; unit?: string; lim?: string; date: string; over?: boolean; limited?: boolean;
	found?: { name: string; max: number; unit: string }[];
}

export interface SiResult {
	date: string; name: string; q?: '<' | '>'; value?: number; unit?: string; lim?: string;
	cls?: 'health' | 'indicator'; card?: string; open?: boolean; accepted?: boolean;
}

export interface SiIndicator {
	name: string; q?: '<' | '>'; value?: number; unit?: string; lim?: string; date: string; over?: boolean;
	cls: 'indicator' | 'info'; n: number; n_over?: number; last_over?: string;
}

export interface SiZone {
	id: string; name: string; operator?: string; system?: string; users?: number;
	region?: string; region_name?: string; nuts?: string; nuts_name?: string; source?: string; treatment?: string;
	n_samples: number; n_samples_all: number; first_sample?: string; last_sample: string; first_year: number;
	current?: boolean; replaced_by?: string; replaced_name?: string;
	n_nesk?: number; n_flag_only?: number; last_flag_only?: string;
	n_open: number; open_names?: string[]; n_over_health: number; past_names?: string[]; last_over_health?: string;
	accepted_names?: string[];
	n_bact_recent: number; bact_names?: string[]; n_bact?: number; last_bact?: string;
	n_ind_chem?: number; ind_chem_names?: string[];
	status: SiStatus;
	cards?: SiCard[];
	open?: SiResult[];
	failed?: SiResult[];
	n_failed?: number;
	indicators?: SiIndicator[];
	years?: { year: number; n: number; n_nesk?: number }[];
}

export interface SiSearchItem { id: string; name: string; kind: 'zone'; sub?: string }

export const SI_TITLE: Record<SiStatus, string> = {
	act: 'Needs attention',
	watch: 'Worth knowing',
	ok: 'No concerns on record',
	unknown: 'No recent tests'
};

export const SI_SHORT: Record<SiStatus, string> = {
	act: 'Needs attention',
	watch: 'Worth knowing',
	ok: 'No concerns',
	unknown: 'No recent tests'
};

/** Card titles in English with the Slovenian term. */
export const CARDS: Record<SiCardKey, { label: string; sl: string }> = {
	bacteria: { label: 'E. coli and enterococci', sl: 'E. coli in enterokoki' },
	lead: { label: 'Lead', sl: 'Svinec' },
	pfas: { label: 'PFAS (sum of 20)', sl: 'Skupno PFAS' },
	nitrate: { label: 'Nitrate and nitrite', sl: 'Nitrat in nitrit' },
	arsenic: { label: 'Arsenic', sl: 'Arzen' },
	pesticides: { label: 'Pesticides', sl: 'Pesticidi in metaboliti' },
	byproducts: { label: 'Disinfection by-products', sl: 'Stranski produkti dezinfekcije' },
	metals: { label: 'Other metals and elements', sl: 'Kovine in drugi elementi' },
	other: { label: 'Fluoride and other chemicals', sl: 'Fluorid in druge snovi' },
	coliforms: { label: 'Indicator bacteria', sl: 'Koliformne bakterije, C. perfringens' }
};

export const CARD_ORDER: SiCardKey[] = [
	'bacteria', 'lead', 'pfas', 'nitrate', 'arsenic', 'pesticides', 'byproducts', 'metals', 'other', 'coliforms'
];

// National authority pages (linked instead of making health statements here).
export const LINKS = {
	results: 'https://mpv.si/rezultati',
	notices: 'https://mpv.si/obvestila',
	nijz: 'https://nijz.si/moje-okolje/pitna-voda/',
	boil: 'https://nijz.si/moje-okolje/pitna-voda/navodila-o-prekuhavanju-vode/',
	lead: 'https://nijz.si/moje-okolje/svinec/',
	reports: 'https://nijz.si/moje-okolje/pitna-voda/letna-porocila-o-pitni-vodi-v-sloveniji/',
	regions: 'https://nijz.si/regije/',
	inspectorate: 'https://www.gov.si/drzavni-organi/organi-v-sestavi/zdravstveni-inspektorat/',
	decree: 'https://pisrs.si/pregledPredpisa?id=URED8706'
};

/** A number as the lab reported it, without float noise. */
export function fmtNum(v: number): string {
	if (v === 0) return '0';
	const a = Math.abs(v);
	const s = a >= 100 ? v.toFixed(0) : a >= 1 ? String(+v.toPrecision(3)) : String(+v.toPrecision(2));
	// Tiny values: avoid "1e-5".
	return /e/.test(s) ? v.toFixed(6).replace(/0+$/, '') : s;
}

/** "<0.0005 µg/L" is below what the lab can measure: say so plainly. */
export function result(q: string | undefined, v: number | undefined, unit: string | undefined): string {
	if (v == null) return '–';
	const u = unit ? ` ${unit}` : '';
	if (q === '<') return `below ${fmtNum(v)}${u} (not quantified)`;
	if (q === '>') return `above ${fmtNum(v)}${u}`;
	return `${fmtNum(v)}${u}`;
}

/** Short form for tables. */
export function resultShort(q: string | undefined, v: number | undefined, unit: string | undefined): string {
	if (v == null) return '–';
	return `${q ?? ''}${fmtNum(v)}${unit ? ` ${unit}` : ''}`;
}

export const date = (d: string | null | undefined): string =>
	d ? new Date(d + 'T00:00:00').toLocaleDateString('en-GB', { year: 'numeric', month: 'short', day: 'numeric' }) : '';

const list = (xs: string[] | undefined, max = 4): string => {
	const u = [...new Set(xs ?? [])];
	return u.slice(0, max).join(', ') + (u.length > max ? ` and ${u.length - max} more` : '');
};

/** Zone names come in upper or mixed case. */
export const zoneName = (s: string): string =>
	s === s.toUpperCase()
		? s.toLowerCase().replace(/(^|[\s\-/('’.,])(\p{L})/gu, (_m, a: string, b: string) => a + b.toUpperCase())
		: s;

/** The bottom line for a supply zone. */
export function siVerdict(z: SiZone, since: string): Verdict {
	const level: Tone = z.status;
	const reasons: string[] = [];
	const gaps: string[] = [];

	const open = z.open ?? [];
	for (const o of open.slice(0, 4)) {
		reasons.push(
			`${o.name}: the latest result, ${resultShort(o.q, o.value, o.unit)} on ${date(o.date)}, is above the legal limit of ${o.lim}. No passing result since.` +
				(o.card === 'lead' ? ' MPV samples are taken at a tap inside a building, so a high lead result may come from that building’s own pipes.' : '')
		);
	}
	if (open.length > 4) reasons.push(`Also over the limit on the latest test: ${list(open.slice(4).map((o) => o.name), 6)}.`);
	const accepted = new Set(z.accepted_names ?? []);
	const past = (z.past_names ?? []).filter((n) => !accepted.has(n));
	if (past.length) reasons.push(`Over a health-based limit earlier in the period (${list(past)}); later results of the same parameter passed.`);
	if (accepted.size) reasons.push(`${list([...accepted])} was over its limit in a sample that NLZOH still marked compliant, probably under an official exemption that the published file does not record.`);
	if (z.n_bact_recent) reasons.push(`Indicator bacteria (${list(z.bact_names)}) were found ${z.n_bact_recent} ${plural(z.n_bact_recent, 'time')} in the last 12 months. They signal that the source, treatment or network may let germs through; they are not themselves a health limit.`);
	if (z.n_flag_only) reasons.push(`NLZOH marked ${z.n_flag_only} ${plural(z.n_flag_only, 'sample')} in the last 12 months as not compliant without a value over a numeric limit in the published file (for example an unusual taste, smell or colony count).`);
	if (level === 'ok') reasons.push(`Sampled ${z.n_samples} ${plural(z.n_samples, 'time')} since ${since}; every health-based result met its limit.`);
	if (level === 'unknown') reasons.push(`No state monitoring sample since ${since} is in the published files. The last one was on ${date(z.last_sample)}.`);

	const tested = new Set((z.cards ?? []).map((c) => c.card));
	if (z.status !== 'unknown') {
		if (!tested.has('lead')) gaps.push(`no lead result since ${since}`);
		if (!tested.has('pfas')) gaps.push(`no PFAS result since ${since}`);
		if (!tested.has('pesticides')) gaps.push(`no pesticide result since ${since}`);
	}
	gaps.push('the operator’s own checks (internal control), which are published by each operator, not in this data');

	const summary =
		level === 'act'
			? 'The most recent state monitoring test of at least one health-based parameter was over its legal limit. This is a test result, not a legal violation: the operator and the health inspectorate decide what must be done, and the operator must tell users if the water should not be drunk or must be boiled.'
			: level === 'watch'
				? 'State monitoring found something in the last three years. Later tests passed, or it was a warning sign rather than a health limit. It is not necessarily a problem today; the details are below.'
				: level === 'ok'
					? 'Nothing in the state monitoring results points to a problem. That reflects what was tested, and how often, not a guarantee about your own tap.'
					: 'There are no recent state monitoring results for this zone. That is not the same as clean water.';
	return { level, title: SI_TITLE[z.status], summary, reasons, gaps };
}

/** One sentence per card. */
export function cardLine(c: SiCard, since: string): string {
	const n = `${c.n} ${plural(c.n, 'sample')}`;
	if (c.state === 'act') return 'The latest result is over the limit and nothing has passed since.';
	if (c.state === 'info') return `Measured in ${n} since ${since}. No legal limit applied to these results yet.`;
	if (c.card === 'coliforms') {
		if (c.state === 'watch') return `Found ${c.n_over_recent} ${plural(c.n_over_recent ?? 0, 'time')} in the last 12 months${c.last_over ? `, last on ${date(c.last_over)}` : ''}.`;
		if (c.n_over) return `Found ${c.n_over} ${plural(c.n_over, 'time')} since ${since}, none in the last 12 months.`;
		return `Tested in ${n} since ${since}; none found.`;
	}
	if (c.state === 'watch') {
		if (c.n_accepted && c.n_accepted === c.n_over) return `Over the limit ${c.n_over} ${plural(c.n_over ?? 0, 'time')} in samples NLZOH still marked compliant (probably under an exemption).`;
		return `Over the limit ${c.n_over} ${plural(c.n_over ?? 0, 'time')} since ${since}${c.last_over ? `, last on ${date(c.last_over)}` : ''}; later results passed.`;
	}
	return `Tested in ${n} since ${since}; all met the limit.`;
}
