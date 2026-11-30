// Chile: types and wording for the /cl pages. The status level comes from the
// pipeline (pipeline/sql/intl/cl/04_service_summary.sql); this file only words it.
import { plural } from '$lib/format';
import type { Tone, Verdict } from '$lib/status';

export type ClStatus = 'act' | 'watch' | 'ok' | 'unknown';
export type ClGroup =
	| 'bacteria' | 'arsenic' | 'lead' | 'nitrate' | 'metals' | 'dbp' | 'organics' | 'turbidity' | 'chlorine' | 'taste';
export type ClVerdictCode = 'pass' | 'fail' | 'not_reported' | 'no_service' | 'pending';

export interface ClSource {
	name: string; publisher: string; url: string; licence: string; licence_url?: string;
	attribution: string; retrieved: string;
}

export interface ClMeta {
	country: 'cl'; name: string; built: string;
	/** "2026-06": the month of the latest SISS file. */
	data_through: string; window_start: string; history_start: string;
	unit: string; units: string; status_rule: string; sources: ClSource[];
	counts: {
		services: number; companies: number; comunas: number; map_comunas: number; services_unplaced?: number;
		tests: number; failures: number; failures_history: number;
		status_act?: number; status_watch?: number; status_ok?: number; status_unknown?: number;
	};
	regions: { code?: string; name?: string; services: number; act?: number; watch?: number; ok?: number; unknown?: number }[];
	companies: { name: string; short: string; services: number; act?: number; watch?: number }[];
	act_drivers: { name: string; services: number }[];
	/** SISS's own footnotes from the latest file, in Spanish. */
	siss_notes?: string[];
}

/** One parameter group on a service page. Missing keys mean null/false/0. */
export interface ClCard {
	grp: ClGroup; status: ClStatus;
	n_params: number; n_params_tested?: number;
	/** Monthly results in the window, summed over the group's parameters. */
	n_tests?: number;
	fail_names?: string[];
	/** Headline parameter: its latest result. */
	name: string; value?: number; text?: string; unit?: string; lim?: string; month?: string;
	verdict?: ClVerdictCode; n_fail?: number;
}

export interface ClParam {
	code: string; name: string; grp: ClGroup; type: 'I' | 'II' | 'IV' | 'V'; health?: boolean;
	n_tests?: number; n_fail?: number; n_not_reported?: number; n_pending?: number;
	month?: string; verdict?: ClVerdictCode; value?: number; text?: string; unit?: string; lim?: string; open?: boolean;
}

export interface ClFailure {
	month: string; name: string; grp: ClGroup; health?: boolean;
	value?: number; text?: string; unit?: string; lim?: string;
	/** SISS footnote: 1 = the monthly average met the limit but samples exceeded it. */
	note?: number;
}

export interface ClService {
	id: string; name: string; name_siss: string; company: string; company_short: string;
	comunas?: { code: string; name: string }[];
	loc_method?: 'manual' | 'comuna' | 'place'; loc_note?: string;
	region?: string; region_name?: string;
	first_month?: string; last_test?: string;
	months_tested?: number; months_no_service?: number; n_tests?: number;
	n_open?: number; open_names?: string[]; n_past?: number; past_names?: string[];
	n_ind?: number; ind_names?: string[]; last_fail?: string; n_fail_history?: number;
	n_not_reported?: number; not_reported_names?: string[];
	status: ClStatus;
	cards?: ClCard[]; params?: ClParam[]; failures?: ClFailure[];
}

export interface ClComuna {
	code: string; name: string; province?: string; region: string; region_name: string;
	n_services: number; n_act?: number; n_watch?: number; n_ok?: number; n_unknown?: number; worst: ClStatus;
	services?: { id: string; name: string; company: string; status: ClStatus; open_names?: string[]; n_comunas?: number }[];
}

export interface ClSearchItem { id: string; name: string; kind: 'comuna' | 'service'; sub?: string }

export const CL_TITLE: Record<ClStatus, string> = {
	act: 'Needs attention',
	watch: 'Worth knowing',
	ok: 'No concerns on record',
	unknown: 'No recent tests'
};

/** Card titles in English, with the term SISS uses. */
export const GROUPS: Record<ClGroup, { label: string; es: string; indicator?: boolean }> = {
	bacteria: { label: 'Coliform bacteria', es: 'Coliformes totales' },
	arsenic: { label: 'Arsenic', es: 'Arsénico' },
	lead: { label: 'Lead', es: 'Plomo' },
	nitrate: { label: 'Nitrate and nitrite', es: 'Nitratos y nitritos' },
	metals: { label: 'Other metals and minerals', es: 'Elementos esenciales y no esenciales' },
	dbp: { label: 'Disinfection by-products', es: 'Productos secundarios de la desinfección' },
	organics: { label: 'Solvents and pesticides', es: 'Sustancias orgánicas y plaguicidas' },
	turbidity: { label: 'Turbidity (cloudiness)', es: 'Turbiedad', indicator: true },
	chlorine: { label: 'Free chlorine', es: 'Cloro libre residual', indicator: true },
	taste: { label: 'Taste, odour and appearance', es: 'Parámetros organolépticos', indicator: true }
};

export const GROUP_ORDER: ClGroup[] = ['bacteria', 'arsenic', 'lead', 'nitrate', 'metals', 'dbp', 'organics', 'turbidity', 'chlorine', 'taste'];

const TYPE_LABEL: Record<ClParam['type'], string> = {
	I: 'Type I · microbiological and turbidity',
	II: 'Type II · chemicals of importance for health',
	IV: 'Type IV · taste, odour and appearance',
	V: 'Type V · disinfection'
};
export const typeLabel = (t: ClParam['type']): string => TYPE_LABEL[t];

// SISS's words in the value and limit columns.
const WORDS: Record<string, string> = {
	Ausencia: 'absent', Presencia: 'present',
	'Sin Olor': 'no odour', 'Con Olor': 'odour', 'Olor a Cloro': 'smell of chlorine',
	'Sin Sabor': 'no taste', 'Con Sabor': 'taste'
};

const UNITS: Record<string, string> = {
	'mg/L': 'mg/L', 'ug/L': 'µg/L', NTU: 'NTU', NMP: '', Razón: '', Unidades: '', 'U Pt/Co': 'Pt-Co units'
};
export const unit = (u: string | undefined): string => (u == null ? '' : (UNITS[u] ?? u));

const fmt = (x: number): string => (Math.abs(x) >= 100 ? Math.round(x).toLocaleString('en-US') : String(+x.toPrecision(3)));

/** A monthly result as published: a number with its unit, or SISS's word. */
export function result(v: number | undefined, text: string | undefined, u: string | undefined): string {
	if (v != null) {
		const un = unit(u);
		return un ? `${fmt(v)} ${un}` : fmt(v);
	}
	if (text) return WORDS[text] ?? text;
	return '–';
}

/** The NCh409/1 limit as SISS prints it: "0.01" -> "0.01 mg/L or less", "0.2 - 2.0" -> "between 0.2 and 2.0 mg/L". */
export function limit(lim: string | undefined, u: string | undefined, code?: string): string {
	if (!lim) return '';
	if (WORDS[lim]) return lim === 'Ausencia' ? 'none' : WORDS[lim];
	const un = unit(u);
	const range = lim.match(/^([\d.]+)\s*-\s*([\d.]+)$/);
	if (range) return `between ${range[1]} and ${range[2]}${un ? ' ' + un : ''}`;
	const x = Number(lim);
	const shown = Number.isFinite(x) ? String(+x.toPrecision(3)) : lim;
	if (u === 'Razón') return `sum of ratios ${shown} or less`;
	return `${shown}${un ? ' ' + un : ''} or less${code === 'TURBIEDAD' ? ' (monthly average)' : ''}`;
}

const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
/** "2026-06-01" or "2026-06" -> "June 2026". */
export const month = (d: string | null | undefined): string => {
	if (!d) return '';
	const [y, m] = d.split('-');
	return `${MONTHS[+m - 1]} ${y}`;
};

const list = (xs: string[] | undefined, max = 4): string => {
	const u = [...new Set(xs ?? [])];
	return u.slice(0, max).join(', ') + (u.length > max ? ` and ${u.length - max} more` : '');
};

/** The bottom line for a service area. */
export function clVerdict(s: ClService, m: ClMeta): Verdict {
	const level: Tone = s.status;
	const reasons: string[] = [];
	const gaps: string[] = [];
	const since = month(m.window_start);
	const params = s.params ?? [];

	for (const p of params.filter((p) => p.open).slice(0, 4)) {
		reasons.push(
			`${p.name}: SISS judged the latest published result, ${result(p.value, p.text, p.unit)} in ${month(p.month)}, as not meeting the legal limit (${limit(p.lim, p.unit, p.code)}). No passing result has been published since.`
		);
	}
	if (s.n_past) reasons.push(`Failed a health-based limit earlier in the period (${list(s.past_names)}); later results of the same parameter passed.`);
	if (s.n_ind) reasons.push(`An indicator did not meet the standard at least once since ${since}: ${list(s.ind_names)}. Indicators point to treatment, disinfection or taste problems; they are not health limits.`);
	if (level === 'ok') reasons.push(`Results were published for ${s.months_tested ?? 0} of the last 12 months, and every one SISS evaluated met the standard.`);
	if (level === 'unknown') {
		reasons.push(s.months_no_service
			? `SISS reports that no water was delivered through the network (“Sin Servicio”) in ${s.months_no_service} of the last 12 months, so there are no results.`
			: `No result since ${since} is in the published files.`);
	}
	if (s.n_not_reported) reasons.push(`The company did not report ${s.n_not_reported} ${plural(s.n_not_reported, 'monthly result')} SISS expected (“No Informado”)${s.not_reported_names?.length ? `: ${list(s.not_reported_names)}` : ''}. That does not change the bottom line.`);

	const tested = new Set((s.cards ?? []).filter((c) => (c.n_tests ?? 0) > 0).map((c) => c.grp));
	if (!tested.has('lead')) gaps.push(`no lead result since ${since}`);
	if (!tested.has('arsenic')) gaps.push(`no arsenic result since ${since}`);
	gaps.push('PFAS, which are not among the 43 parameters SISS reports');

	const summary =
		level === 'act'
			? 'The most recent result SISS published for at least one health-based parameter did not meet the national standard (NCh409/1). This is a test result reported by the company and evaluated by the regulator, not a fine and not a finding that the water is unsafe to drink. For current advice, ask the company or the regional health authority (SEREMI de Salud).'
			: level === 'watch'
				? 'Something did not meet the standard in the last 12 months: a health-based result that later passed, or an indicator such as turbidity, chlorine or taste. It is not necessarily a problem today; the details are below.'
				: level === 'ok'
					? 'Nothing in the published results points to a problem. That reflects what the company tested and reported, not a guarantee about your own tap.'
					: 'There are no recent published results for this service area. That is not the same as clean water.';
	return { level, title: CL_TITLE[s.status], summary, reasons, gaps };
}

/** One sentence per card. */
export function cardLine(c: ClCard, since: string): string {
	const n = c.n_tests ?? 0;
	if (c.status === 'unknown') return `No result since ${since}. That is not the same as “below the limit”.`;
	if (c.status === 'act') return 'The latest result did not meet the standard and nothing has passed since.';
	if (c.status === 'watch') {
		const what = c.n_params > 1 && c.fail_names?.length ? ` (${c.fail_names.join(', ')})` : '';
		return GROUPS[c.grp].indicator
			? `Did not meet the standard in ${c.n_fail ?? 0} ${plural(c.n_fail ?? 0, 'month')} since ${since}${what}.`
			: `Failed earlier since ${since}${what}; later results passed.`;
	}
	return c.n_params > 1
		? `${c.n_params_tested ?? 0} of ${c.n_params} parameters tested since ${since} (${n} monthly ${plural(n, 'result')}); all met the standard.`
		: `${n} monthly ${plural(n, 'result')} since ${since}; all met the standard.`;
}

export const SISS_QUALITY = 'https://www.siss.gob.cl/589/w3-propertyvalue-8974.html';
export const SISS_COMPLAINTS = 'https://www.siss.gob.cl/586/w3-propertyvalue-8996.html';
export const MINSAL = 'https://www.minsal.cl/';
