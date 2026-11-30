// Spain: types and wording for the /es pages. The status level comes from the
// pipeline (pipeline/sql/intl/es/04_network_summary.sql); this file only words it.
import { plural } from '$lib/format';
import type { Tone, Verdict } from '$lib/status';

export type EsStatus = 'act' | 'watch' | 'ok' | 'unknown';
export type EsGroup = 'lead' | 'pfas' | 'nitrate' | 'arsenic' | 'bacteria' | 'pesticides' | 'byproducts' | 'other';

export interface EsSource {
	name: string; publisher: string; url: string; licence: string; licence_url: string;
	attribution: string; retrieved: string; updated?: string;
}

export interface EsMeta {
	country: 'es'; name: string; built: string; data_through: string; window_start: string; recent_start: string;
	unit: string; units: string; status_rule: string; sources: EsSource[];
	counts: { networks: number; networks_older?: number; municipalities: number; municipalities_with_networks: number;
		samples: number; results: number; health_results: number;
		status_act?: number; status_watch?: number; status_ok?: number; status_unknown?: number };
	regions: { name: string; networks: number; act?: number; watch?: number; ok?: number; unknown?: number }[];
	act_drivers: { name: string; networks: number }[];
}

/** One parameter group on a network page. Missing keys mean null/false/0. */
export interface EsCard {
	grp: EsGroup;
	state: 'act' | 'watch' | 'ok';
	/** Samples in the window in which the group was tested. */
	n: number;
	last_test?: string;
	/** Latest result of the headline parameter (the highest one on that date). */
	name?: string; value?: number; unit?: string; lim?: number; date?: string; over?: boolean;
	n_over?: number; last_over?: string; n_cond?: number; n_cond_dbp?: number; over_names?: string[];
}

export type EsFailKind = 'limit' | 'cond' | 'watchlist' | 'unfit' | 'micro' | 'indicator';

export interface EsFailed {
	date: string; name: string; value: number; unit?: string; lim?: number; lim_alt?: number; unfit?: number;
	kind: EsFailKind; open?: boolean; point?: string; grp?: string;
}

export interface EsNetwork {
	id: string; name: string; operator?: string; muni?: string; muni_name?: string;
	prov?: string; prov_name?: string; ccaa?: string;
	n_samples?: number; first_sample?: string; last_sample?: string; n_points?: number; n_vigilancia?: number;
	n_health_samples?: number; last_health?: string;
	n_open?: number; n_over_lim?: number; last_over_lim?: string; past_names?: string[];
	n_cond?: number; cond_names?: string[]; n_cond_dbp?: number; cond_dbp_names?: string[];
	n_watchlist?: number; watchlist_names?: string[];
	n_unfit?: number; unfit_names?: string[];
	n_micro?: number; micro_names?: string[];
	n_ind?: number; ind_names?: string[];
	status: EsStatus;
	/** Sampled in the latest data year; otherwise probably renamed, merged or closed. */
	current?: boolean;
	munis?: { code: string; name: string }[];
	cards?: EsCard[];
	open?: { name: string; value: number; unit?: string; lim?: number; date: string; grp?: string }[];
	failed?: EsFailed[];
}

export interface EsMuni {
	code: string; name: string; prov: string; prov_name?: string; ccaa_code?: string; ccaa_name?: string;
	n_networks: number; n_old?: number; n_act?: number; n_watch?: number; n_ok?: number; n_unknown?: number;
	last_sample?: string; n_samples?: number; worst: EsStatus;
	networks?: { id: string; name: string; status: EsStatus; current?: boolean; operator?: string; last?: string }[];
}

export interface EsSearchItem { id: string; name: string; kind: 'municipality' | 'network'; sub?: string }

export const ES_TITLE: Record<EsStatus, string> = {
	act: 'Needs attention',
	watch: 'Worth knowing',
	ok: 'No concerns on record',
	unknown: 'No recent tests'
};

/** Card titles, in English with the Spanish term used in the files. */
export const GROUPS: Record<EsGroup, { label: string; es: string }> = {
	lead: { label: 'Lead', es: 'Plomo' },
	pfas: { label: 'PFAS (PFOA, PFOS, PFNA, PFHxS)', es: 'Sustancias perfluoroalquiladas' },
	nitrate: { label: 'Nitrate and nitrite', es: 'Nitrato y nitritos' },
	arsenic: { label: 'Arsenic', es: 'Arsénico' },
	bacteria: { label: 'E. coli, enterococci, Clostridium', es: 'Parámetros microbiológicos' },
	pesticides: { label: 'Pesticides', es: 'Plaguicidas' },
	byproducts: { label: 'Disinfection by-products', es: 'Subproductos de desinfección' },
	other: { label: 'Other health-based limits', es: 'Otros parámetros químicos' }
};

export const GROUP_ORDER: EsGroup[] = ['lead', 'pfas', 'nitrate', 'arsenic', 'bacteria', 'pesticides', 'byproducts', 'other'];

export const MINISTRY_WATER = 'https://www.sanidad.gob.es/areas/sanidadAmbiental/calidadAguas/aguasConsumoHumano/home.htm';
export const SINAC_CITIZEN = 'https://sinac.sanidad.gob.es/CiudadanoWeb/ciudadano/informacionAbastecimientoActionEntrada.do';
export const RD_3_2023 = 'https://www.boe.es/buscar/act.php?id=BOE-A-2023-628';

const fmt = (v: number): string =>
	v === 0 ? '0' : Math.abs(v) >= 100 ? v.toLocaleString('en-GB', { maximumFractionDigits: 0 }) : String(+v.toPrecision(3));

/** Units as written in the files, tidied for reading. */
export function unit(u: string | undefined): string {
	if (!u) return '';
	return u.replace('UFC/100 ml', 'CFU per 100 mL').replace('UFC/L', 'CFU per litre').replace('UFP/100 ml', 'PFU per 100 mL')
		.replace('UFC/1 ml', 'CFU per mL').replace('Unidades pH', '').replace('UNF', 'NTU').replace('a 20ºC', 'at 20 °C');
}

/** A value with its unit. The files have no "<" qualifier: 0 usually means not detected. */
export function value(v: number | undefined, u: string | undefined): string {
	if (v == null) return '–';
	const un = unit(u);
	return un ? `${fmt(v)} ${un}` : fmt(v);
}

export function limit(lim: number | undefined, u: string | undefined): string {
	if (lim == null) return '';
	return lim === 0 ? `zero ${unit(u)}`.trim() : `${value(lim, u)} or less`;
}

export const date = (d: string | null | undefined): string =>
	d ? new Date(d + 'T00:00:00').toLocaleDateString('en-GB', { year: 'numeric', month: 'short', day: 'numeric' }) : '';

const list = (xs: string[] | undefined, max = 4): string => {
	const u = [...new Set(xs ?? [])];
	return u.slice(0, max).join(', ') + (u.length > max ? ` and ${u.length - max} more` : '');
};

/** Network names are upper case in the files. */
export const netName = (s: string): string =>
	s.toLowerCase().replace(/(^|[\s\-/('’.])(\p{L})/gu, (_m, a: string, b: string) => a + b.toUpperCase());

/** The bottom line for a distribution network. */
export function esVerdict(n: EsNetwork, firstYear: string, lastYear: string): Verdict {
	const level: Tone = n.status;
	const reasons: string[] = [];
	const gaps: string[] = [];
	const since = firstYear;

	const open = n.open ?? [];
	for (const o of open.slice(0, 4)) {
		reasons.push(
			`${o.name}: the latest result, ${value(o.value, o.unit)} on ${date(o.date)}, is above the legal limit (${limit(o.lim, o.unit)}). No passing result since in this network.` +
				(o.grp === 'lead' ? ' Lead usually comes from a building’s own pipes, so one sample describes one tap.' : '')
		);
	}
	if (open.length > 4) reasons.push(`Also over the limit on the latest test: ${list(open.slice(4).map((o) => o.name), 6)}.`);
	if (n.n_over_lim) reasons.push(`Over a health-based limit earlier in ${firstYear}–${lastYear} (${list(n.past_names)}); later results of the same parameter passed.`);
	if (n.n_cond) reasons.push(`${list(n.cond_names)} was above the general limit but below the higher value the law allows only in some areas; the files do not say whether it applies here.`);
	if (n.n_watchlist) reasons.push(`A substance on the national watch list was above its reference value: ${list(n.watchlist_names)}.`);
	if (n.n_unfit) reasons.push(`In ${lastYear}, ${list(n.unfit_names)} went above the level at which the law calls water unfit (valor de no aptitud). These are indicator parameters, not health limits.`);
	if (n.n_micro) reasons.push(`Indicator bacteria (${list(n.micro_names)}) were found ${n.n_micro} ${plural(n.n_micro, 'time')} in ${lastYear}. They show that the treatment or network may let germs through; they are not themselves a health limit.`);
	if (level === 'ok') reasons.push(`${n.n_health_samples ?? 0} samples with health-based tests in ${firstYear}–${lastYear}; every result met its limit.`);
	if (level === 'unknown') reasons.push(`No health-based result from ${since} is in the published files${n.n_samples ? ` (only ${n.n_samples} ${plural(n.n_samples, 'sample')} of indicators such as chlorine or turbidity)` : ''}.`);

	const tested = new Set((n.cards ?? []).map((c) => c.grp));
	if (!tested.has('lead')) gaps.push(`no lead result in ${firstYear}–${lastYear}`);
	if (!tested.has('pfas')) gaps.push(`no PFAS result in ${firstYear}–${lastYear}`);
	if (!tested.has('pesticides')) gaps.push(`no pesticide result in ${firstYear}–${lastYear}`);

	const summary =
		level === 'act'
			? 'The most recent result for at least one health-based parameter was over its legal limit. This is a test result, not a legal finding: the regional health authority decides whether the water is fit to drink and what to tell residents, so check its notices and your town hall’s.'
			: level === 'watch'
				? 'The results show something in the last two years. Later tests passed, or it was an indicator rather than a health limit. It is not necessarily a problem today; the details are below.'
				: level === 'ok'
					? 'Nothing in the published results points to a problem. That reflects what was tested, not a guarantee about your own tap.'
					: 'There are no recent health-based results for this network in the published files. That is not the same as clean water.';
	return { level, title: ES_TITLE[n.status], summary, reasons, gaps };
}

/** One sentence per card. */
export function cardLine(c: EsCard, range: string): string {
	if (c.state === 'act') return 'The latest result is over the limit and nothing has passed since.';
	if (c.state === 'watch') {
		if (c.n_over) return `Over the limit ${c.n_over} ${plural(c.n_over, 'time')} in ${range}${c.last_over ? `, last on ${date(c.last_over)}` : ''}; later results passed.`;
		return 'Above the general limit, below the higher value allowed only in some areas.';
	}
	return `Tested in ${c.n} ${plural(c.n, 'sample')} in ${range}; all met the limit.`;
}

export const KIND_LABEL: Record<EsFailKind, string> = {
	limit: 'over a health limit',
	cond: 'over the general limit only',
	watchlist: 'over a watch-list value',
	unfit: 'indicator over the unfit level',
	micro: 'indicator bacteria found',
	indicator: 'indicator over its value'
};
