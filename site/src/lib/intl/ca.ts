// Canada (Ontario): types and wording for the /ca pages. The status level comes from
// the pipeline (pipeline/sql/intl/ca/04_system_summary.sql); this file only words it.
import { num, plural } from '$lib/format';
import type { Tone, Verdict } from '$lib/status';

export type CaStatus = 'act' | 'watch' | 'ok' | 'unknown';
export type CaGroup = 'lead' | 'pfas' | 'nitrate' | 'arsenic' | 'bacteria' | 'coliform' | 'byproducts' | 'organics' | 'other';

export interface CaSource {
	name: string; publisher: string; url: string; licence: string; licence_url: string;
	attribution: string; retrieved: string;
}

export interface CaMeta {
	country: 'ca'; name: string; built: string; data_through: string; window_start: string; recent_start: string;
	fiscal_years: string[]; unit: string; units: string; scope: string; status_rule: string; sources: CaSource[];
	counts: {
		systems: number; systems_older?: number; municipalities: number; municipalities_with_systems: number;
		results: number; results_over: number; results_243: number; facilities_243: number; facilities_243_lead_over: number;
		awqis: number; orders: number; convictions: number;
		status_act?: number; status_watch?: number; status_ok?: number; status_unknown?: number;
	};
	/** Current systems placed in at least one municipality: all, residential, municipal residential. */
	match: { systems: number; placed: number; res: number; res_placed: number; mun: number; mun_placed: number };
	categories: { code: string; name: string; systems: number; act?: number; watch?: number; ok?: number; unknown?: number }[];
	act_drivers: { name: string; systems: number }[];
	map: { features: number; mb: number };
}

/** One parameter group on a system page. Missing keys mean null/false/0. */
export interface CaCard {
	grp: CaGroup;
	state: 'act' | 'watch' | 'ok';
	/** Results in the window. */
	n: number;
	n_params?: number;
	/** Latest result of the headline parameter (not household plumbing). */
	name?: string; value?: number; rq?: string; unit?: string; lim?: string; date?: string; over?: boolean;
	n_over?: number; last_over?: string; n_over_recent?: number; over_names?: string[];
	/** Lead only: household-tap samples in the latest fiscal year with any (pl_fy = its start year). */
	pl_n?: number; pl_over?: number; pl_fy?: number; pl_max?: number;
}

export interface CaFailed {
	date: string; name: string; rq?: string; unit?: string; lim?: string; sample_type?: string;
	health?: boolean; open?: boolean; grp?: CaGroup; plumbing?: boolean;
}

export interface CaSystem {
	id: string; display_name: string; name?: string; owner?: string;
	category: string; category_name: string; residential?: boolean;
	phu?: string; phu_short?: string;
	n_results?: number; n_days?: number; n_params?: number; first_sample?: string; last_sample?: string;
	/** Has a test result in the latest fiscal year. */
	current?: boolean;
	n_open?: number; n_over_health?: number; last_over_health?: string; past_names?: string[];
	plumbing_act?: boolean; n_plumbing_over?: number;
	n_coliform?: number; n_coliform_recent?: number;
	n_awqi?: number; n_bwa?: number; last_awqi?: string;
	n_orders?: number; n_orders_recent?: number; last_order?: string;
	n_convictions?: number; last_conviction?: string;
	insp_rating?: number; insp_fy?: number; insp_deficiencies?: number;
	n_munis?: number;
	status: CaStatus;
	municipalities?: { munid: string; name: string; upper_tier?: string; how: 'located' | 'owner' }[];
	cards?: CaCard[];
	open?: { name: string; rq?: string; unit?: string; lim?: string; date: string; grp?: CaGroup }[];
	plumbing_lead?: { fy: number; n: number; n_over?: number; max_ugl?: number; last_date?: string;
		n_window: number; n_over_window?: number; act?: boolean };
	failed?: CaFailed[];
	awqis?: { date: string; resolved?: string; param?: string; bwa?: boolean }[];
	orders?: { date: string; type?: string; status?: string; directors?: boolean; summary?: string }[];
	convictions?: { date?: string; charged?: string; fine?: number; synopsis?: string }[];
	inspections?: { fy: number; date?: string; type?: string; rating?: number; deficiencies?: number }[];
}

export interface CaMunicipality {
	munid: string; name: string; official?: string; upper_tier?: string; tier: 'lower' | 'single';
	n_systems: number; n_old?: number; n_act?: number; n_watch?: number; n_ok?: number; n_unknown?: number;
	n_res?: number; n_res_act?: number; n_municipal?: number; last_sample?: string;
	map_status: CaStatus; worst: CaStatus;
	systems?: { id: string; name: string; status: CaStatus; category: string; residential?: boolean; current?: boolean;
		owner?: string; last?: string; how: 'located' | 'owner' }[];
	lead_strategy?: { name_in_file: string; identified?: string; strategy?: string; cc_status?: string; lsl_status?: string };
}

export interface CaSearchItem { id: string; name: string; kind: 'municipality' | 'system'; sub?: string }

export const CA_TITLE: Record<CaStatus, string> = {
	act: 'Needs attention',
	watch: 'Worth knowing',
	ok: 'No concerns on record',
	unknown: 'No recent tests'
};

/** Card titles. */
export const GROUPS: Record<CaGroup, { label: string; note?: string }> = {
	lead: { label: 'Lead' },
	pfas: { label: 'PFAS' },
	nitrate: { label: 'Nitrate and nitrite' },
	arsenic: { label: 'Arsenic' },
	bacteria: { label: 'E. coli' },
	coliform: { label: 'Total coliform bacteria', note: 'indicator' },
	byproducts: { label: 'Disinfection by-products', note: 'THMs, HAAs, bromate …' },
	organics: { label: 'Pesticides and solvents' },
	other: { label: 'Other chemical standards', note: 'fluoride, uranium, metals …' }
};

export const GROUP_ORDER: CaGroup[] = ['lead', 'pfas', 'nitrate', 'arsenic', 'bacteria', 'coliform', 'byproducts', 'organics', 'other'];

export const CATEGORY_HELP: Record<string, string> = {
	LMRS: 'a municipal system supplying homes in a town or city',
	SMRS: 'a small municipal system supplying homes',
	NMYRRS: 'a private system supplying homes all year (a trailer park, condominium or subdivision)',
	NMSRS: 'a private system supplying seasonal homes or cottages',
	LMNRS: 'a municipal system that supplies no homes',
	SMNRS: 'a small municipal system that supplies no homes',
	LNMNRS: 'a large private system that supplies no homes (a campground, resort or business)',
	SNMNRS: 'a small private system serving a designated facility or business (a camp, care home, church or restaurant)'
};

const NAMES: Record<string, string> = {
	'Escherichia Coli': 'E. coli',
	'Total coliform': 'Total coliform',
	'NITRATE (as nitrogen)': 'Nitrate (as nitrogen)',
	'NITRITE (as nitrogen)': 'Nitrite (as nitrogen)',
	'Trihalomethanes (total)': 'Trihalomethanes (THMs)',
	'Total Haloacetic acids': 'Haloacetic acids (HAAs)'
};
export const pname = (s: string | undefined): string => (s ? (NAMES[s] ?? s) : '');

/** Units as written in the files, tidied for reading. */
export function unit(u: string | undefined): string {
	if (!u) return '';
	const U = u.toUpperCase();
	return ({ 'UG/L': 'µg/L', 'MG/L': 'mg/L', 'BQ/L': 'Bq/L', 'CFU/100ML': 'per 100 mL', 'MPN/100ML': 'per 100 mL (MPN)',
		'C/100ML': 'per 100 mL', 'P/A/100ML': '' } as Record<string, string>)[U] ?? u;
}

/** The standard as printed in the file: ".01 MG/L" -> "0.01 mg/L (10 µg/L)"; "0 CFU/100ML" -> "not detectable". */
export function limit(raw: string | undefined): string {
	if (!raw) return '';
	const m = raw.trim().match(/^([\d.]+)\s*(.*)$/);
	if (!m) return raw;
	const v = Number(m[1]);
	const u = m[2].toUpperCase();
	if (u.includes('/100ML')) return v === 0 ? 'not detectable' : `${v} ${unit(u)}`;
	if (u === 'MG/L' && v < 1) {
		const ug = +(v * 1000).toPrecision(6);
		return `${v} mg/L (${ug.toLocaleString('en-CA')} µg/L)`;
	}
	return `${v} ${unit(u)}`;
}

/** A result as the lab reported it ("<0.1", "12", "present"), with its unit. */
export function result(rq: string | undefined, u: string | undefined): string {
	if (rq == null || rq === '') return '–';
	if (rq === 'present') return 'present';
	if (rq === 'absent') return 'absent';
	const below = rq.startsWith('<');
	const n = rq.replace(/^[<>]/, '');
	const shown = /^[\d.]+$/.test(n) ? String(+n) : n;
	const un = unit(u);
	return `${below ? 'below ' : rq.startsWith('>') ? 'above ' : ''}${shown}${un ? ' ' + un : ''}`;
}

export const date = (d: string | null | undefined): string =>
	d ? new Date(d + 'T00:00:00').toLocaleDateString('en-CA', { year: 'numeric', month: 'short', day: 'numeric' }) : '';

/** Fiscal year starting 1 April of y: 2024 -> "2024-25". */
export const fy = (y: number | undefined): string => (y ? `${y}-${String((y + 1) % 100).padStart(2, '0')}` : '');

const list = (xs: string[] | undefined, max = 4): string => {
	const u = [...new Set((xs ?? []).map(pname))];
	return u.slice(0, max).join(', ') + (u.length > max ? ` and ${u.length - max} more` : '');
};

/** The bottom line for a drinking-water system. */
export function caVerdict(s: CaSystem, m: Pick<CaMeta, 'fiscal_years'>): Verdict {
	const level: Tone = s.status;
	const since = m.fiscal_years[0];
	const latest = m.fiscal_years[m.fiscal_years.length - 1];
	const reasons: string[] = [];
	const gaps: string[] = [];
	const pl = s.plumbing_lead;

	if (s.n_orders_recent) {
		reasons.push(`The ministry issued ${s.n_orders_recent === 1 ? 'an order' : `${s.n_orders_recent} orders`} to this system in ${latest}, requiring the owner to correct how it is run. The order is summarised below.`);
	}
	const open = s.open ?? [];
	for (const o of open.slice(0, 4)) {
		reasons.push(`${pname(o.name)}: the latest result, ${result(o.rq, o.unit)} on ${date(o.date)}, is over Ontario’s standard (${limit(o.lim)}). No passing result since.`);
	}
	if (open.length > 4) reasons.push(`Also over the standard on the latest test: ${list(open.slice(4).map((o) => o.name), 6)}.`);
	if (pl && pl.act) {
		reasons.push(`Lead: ${pl.n_over ?? 0} of ${pl.n} ${plural(pl.n, 'sample')} from household or building taps in ${fy(pl.fy)} were over the 10 µg/L standard (highest ${num(pl.max_ugl)} µg/L). Lead at the tap usually comes from a building’s own service line and plumbing, so each sample describes one building.`);
	}
	if (s.n_over_health && (s.past_names?.length ?? 0) > 0) {
		reasons.push(`Over a health-based standard earlier in the period (${list(s.past_names)}); later results of the same parameter passed.`);
	}
	if (pl && !pl.act && pl.n_over_window) {
		reasons.push(`Lead: ${pl.n_over_window} of ${pl.n_window} household-tap ${plural(pl.n_window, 'sample')} since ${since} were over the 10 µg/L standard. Each describes one building’s plumbing.`);
	}
	if (s.n_coliform_recent) reasons.push(`Total coliform bacteria were found ${s.n_coliform_recent} ${plural(s.n_coliform_recent, 'time')} in ${latest}. They are a warning sign that germs could get through treatment or the pipes, not a health-based standard here.`);
	if (s.n_bwa) reasons.push(`The system reported a boil-water advisory as an adverse water quality incident ${s.n_bwa === 1 ? 'once' : `${s.n_bwa} times`} since ${since}. Advisories are issued by the local public health unit; check whether one is in force now.`);
	if (s.n_orders && !s.n_orders_recent) reasons.push(`The ministry issued ${s.n_orders === 1 ? 'an order' : `${s.n_orders} orders`} to this system before ${latest}.`);
	if (s.n_convictions) reasons.push(`A court convicted the owner or operator over this system ${s.n_convictions === 1 ? 'once' : `${s.n_convictions} times`} since ${since}${s.last_conviction ? `, most recently on ${date(s.last_conviction)}` : ''}.`);
	if (level === 'ok') reasons.push(`${num(s.n_results ?? 0)} test results since ${since}; every health-based result met Ontario’s standard, and no order or conviction is on record.`);
	if (level === 'unknown') reasons.push(`No test result since ${since} is in the published data.`);

	const tested = new Set((s.cards ?? []).map((c) => c.grp));
	if (!tested.has('lead')) gaps.push(`no lead result since ${since}`);
	gaps.push('no PFAS results: Ontario’s open data has none');
	if (!s.current && level !== 'unknown') gaps.push(`no test result in ${latest}: the system may have closed or changed`);

	const summary =
		level === 'act'
			? 'A recent record for this system needs attention. These are the ministry’s own records, not a judgement that the water is unsafe today: when a result is over a standard, the local public health unit decides whether to issue a drinking-water advisory, so check its notices and the system owner’s.'
			: level === 'watch'
				? 'The record shows something in the last three years: later tests passed, or it was a warning sign rather than a health-based standard. It is not necessarily a problem today; the details are below.'
				: level === 'ok'
					? 'Nothing in the ministry’s records points to a problem. That reflects what was tested and inspected, not a guarantee about your own tap.'
					: 'There are no recent test results for this system in the published data. That is not the same as clean water.';
	return { level, title: CA_TITLE[s.status], summary, reasons, gaps };
}

/** One sentence per card. */
export function cardLine(c: CaCard, since: string, latest: string): string {
	if (c.grp === 'coliform') {
		if (c.n_over_recent) return `Found ${c.n_over_recent} ${plural(c.n_over_recent, 'time')} in ${latest} (of ${num(c.n)} tests since ${since}).`;
		if (c.n_over) return `Found ${c.n_over} ${plural(c.n_over, 'time')} before ${latest}; none in ${latest}.`;
		return `Not found in ${num(c.n)} tests since ${since}.`;
	}
	if (c.state === 'act' && c.grp !== 'lead') return 'The latest result is over the standard and nothing has passed since.';
	if (c.grp === 'lead' && c.pl_n) {
		const share = `${c.pl_over ?? 0} of ${c.pl_n} household-tap ${plural(c.pl_n, 'sample')} in ${fy(c.pl_fy)} over 10 µg/L`;
		if (c.state === 'act') return `${share}: more than 1 in 10.`;
		return `${share}${c.n_over ? `; other lead results over the standard ${c.n_over} ${plural(c.n_over, 'time')}` : ''}.`;
	}
	if (c.state === 'watch') return `Over the standard ${c.n_over} ${plural(c.n_over ?? 0, 'time')} since ${since}${c.last_over ? `, last on ${date(c.last_over)}` : ''}; later results passed.`;
	if (c.n_params && c.n_params > 1) return `${c.n_params} parameters tested, ${num(c.n)} results since ${since}; all met the standard.`;
	return `${num(c.n)} ${plural(c.n, 'result')} since ${since}; all met the standard.`;
}

/** Owner names are upper case in the results file: "VAUGHAN, THE CORPORATION OF THE CITY OF"
 *  -> "Vaughan, the Corporation of the City of". */
export const tidy = (s: string | undefined): string =>
	!s
		? ''
		: s !== s.toUpperCase()
			? s
			: s
					.toLowerCase()
					.replace(/(^|[\s\-/('’.])(\p{L})/gu, (_m, a: string, b: string) => a + b.toUpperCase())
					.replace(/(?<=.)\b(Of|The|And|For|De|Du)\b/g, (w) => w.toLowerCase());

export const LINKS = {
	drinkingWater: 'https://www.ontario.ca/page/drinking-water',
	standards: 'https://www.ontario.ca/laws/regulation/030169',
	lead: 'https://www.ontario.ca/page/flushing-and-sampling-lead',
	phu: 'https://www.ontario.ca/page/public-health-units',
	inspectorReport: 'https://www.ontario.ca/page/2024-2025-chief-drinking-water-inspector-annual-report',
	nonMunicipal: 'https://www.ontario.ca/page/rules-non-municipal-drinking-water-systems',
	wells: 'https://www.ontario.ca/page/wells-your-property'
};
