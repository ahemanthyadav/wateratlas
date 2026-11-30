// Taiwan: types and wording for the /tw pages. The status level comes from the
// pipeline (pipeline/sql/intl/tw/03_township_summary.sql); this file only words it.
import { plural } from '$lib/format';
import type { Tone, Verdict } from '$lib/status';

export type TwStatus = 'act' | 'watch' | 'ok' | 'unknown';
export type TwGroup = 'lead' | 'bacteria' | 'nitrate' | 'arsenic' | 'byproducts' | 'metals' | 'organics' | 'pfas' | 'other' | 'indicators';
export type TwClass = 'health' | 'pfas' | 'indicator';

export interface TwSource {
	name: string; publisher: string; url: string; licence: string; licence_url: string;
	attribution: string; retrieved: string;
}

export interface TwMeta {
	country: 'tw'; name: string; built: string; data_through: string; window_start: string;
	recent_start: string; first_date: string; unit: string; units: string; status_rule: string;
	pfas_from: string; pfas_in_force?: boolean;
	history: { snapshots: number; first_snapshot: string; last_snapshot: string };
	sources: TwSource[];
	counts: {
		townships: number; townships_tested: number; samples: number; results: number; plants: number;
		points: number; lead_results: number; pfas_results: number; samples_unassigned?: number;
		status_act?: number; status_watch?: number; status_ok?: number; status_unknown?: number;
	};
	counties: { code: string; name: string; name_en: string; townships: number; act?: number; watch?: number; ok?: number; unknown?: number; samples?: number }[];
	/** Parameters behind the most flagged townships. */
	drivers: { name: string; cls: TwClass; townships: number }[];
}

/** One parameter group on a township page. Missing keys mean null/false/0. */
export interface TwCard {
	grp: TwGroup;
	state: 'act' | 'watch' | 'ok';
	/** Samples in the window in which the group was tested, and how many parameters. */
	n: number; n_params: number; last_tested: string;
	/** Latest result of the group's headline parameter in the township. */
	name?: string; rq?: string; value?: number; unit?: string; lim?: string; date?: string; over?: boolean; nd?: boolean;
	max_value?: number; max_date?: string;
	n_over?: number; last_over?: string; over_names?: string[]; n_open?: number;
}

export interface TwFailure {
	date: string; plant: string; name: string; item: string; rq: string; unit?: string; lim: string;
	cls: TwClass; grp?: TwGroup; open?: boolean; recent?: boolean;
}

export interface TwPlant { name: string; n: number; first: string; last: string; n_over?: number; n_open?: number }

export interface TwTownship {
	id: string; name: string; name_en: string; county: string; county_en: string; county_code: string;
	n_samples?: number; first_sample?: string; last_sample?: string; n_points?: number; n_plants?: number;
	n_open?: number; n_over?: number; last_over?: string; n_pfas_over?: number;
	n_ind_recent?: number; n_ind?: number; past_names?: string[]; ind_names?: string[];
	n_flag_only?: number; last_flag_only?: string;
	status: TwStatus;
	plants?: TwPlant[]; cards?: TwCard[]; failed?: TwFailure[];
}

export interface TwSearchItem { id: string; name: string; kind: 'township'; sub?: string }

export const TW_TITLE: Record<TwStatus, string> = {
	act: 'Needs attention',
	watch: 'Worth knowing',
	ok: 'No concerns on record',
	unknown: 'No recent tests'
};

export const TW_SHORT: Record<TwStatus, string> = {
	act: 'Needs attention',
	watch: 'Worth knowing',
	ok: 'No concerns',
	unknown: 'No recent tests'
};

/** Card titles, in English with the term used in the Drinking Water Quality Standards. */
export const GROUPS: Record<TwGroup, { label: string; zh: string }> = {
	lead: { label: 'Lead', zh: '鉛' },
	bacteria: { label: 'Bacteria', zh: '細菌性標準' },
	nitrate: { label: 'Nitrate and nitrite', zh: '硝酸鹽氮、亞硝酸鹽氮' },
	arsenic: { label: 'Arsenic', zh: '砷' },
	byproducts: { label: 'Disinfection by-products', zh: '消毒副產物' },
	metals: { label: 'Other metals', zh: '重金屬等' },
	organics: { label: 'Solvents, pesticides and dioxins', zh: '揮發性有機物、農藥、戴奧辛' },
	pfas: { label: 'PFAS', zh: '全氟及多氟烷基物質' },
	other: { label: 'Fluoride and cyanide', zh: '氟鹽、氰鹽' },
	indicators: { label: 'Indicators (taste, look, treatment)', zh: '感觀物質、餘氯、pH' }
};

export const GROUP_ORDER: TwGroup[] = ['lead', 'bacteria', 'nitrate', 'arsenic', 'byproducts', 'metals', 'organics', 'pfas', 'other', 'indicators'];

/** "Lead (鉛)" */
export const pname = (en: string, zh?: string): string => (zh && zh !== en ? `${en} (${zh})` : en);

/** The standard as printed: "0.01" -> "0.01 mg/L or less", "6~8.5" -> "between 6 and 8.5". */
export function limit(lim: string | undefined, unit?: string): string {
	if (!lim) return '';
	const u = unit ? ` ${unit}` : '';
	const r = lim.match(/^([\d.]+)\s*~\s*([\d.]+)$/);
	if (r) return `between ${r[1]} and ${r[2]}${u}`;
	return `${lim}${u} or less`;
}

/** A result as reported: "ND" -> "not detected", "<0.002" -> "below 0.002 mg/L". */
export function result(rq: string | undefined, unit?: string): string {
	if (rq == null || rq === '') return '–';
	const s = rq.trim();
	const u = unit ? ` ${unit}` : '';
	if (/^ND$/i.test(s)) return 'not detected';
	const nd = s.match(/^(?:ND)?\s*<\s*([\d.]+)$/i);
	if (nd) return `not detected (below ${nd[1]}${u})`;
	const gt = s.match(/^>\s*([\d.]+)$/);
	if (gt) return `above ${gt[1]}${u}`;
	return `${s}${u}`;
}

export const date = (d: string | null | undefined): string =>
	d ? new Date(d + 'T00:00:00').toLocaleDateString('en-GB', { year: 'numeric', month: 'short', day: 'numeric' }) : '';

export const month = (d: string | null | undefined): string =>
	d ? new Date(d + 'T00:00:00').toLocaleDateString('en-GB', { year: 'numeric', month: 'long' }) : '';

/** What kind of site a plant name describes, from its suffix. */
export function plantKind(name: string): string {
	if (/加壓站$/.test(name)) return 'booster station';
	if (/水塔$/.test(name)) return 'water tower';
	if (/(淨水場|淨水廠|給水廠|淨水站)$/.test(name)) return 'treatment plant';
	return '';
}

const list = (xs: string[] | undefined, max = 4): string => {
	const u = [...new Set(xs ?? [])];
	return u.slice(0, max).join(', ') + (u.length > max ? ` and ${u.length - max} more` : '');
};

/** The township's full name, "Da'an District (大安區), Taipei City". */
export const placeName = (t: { name: string; name_en: string }): string => `${t.name_en} (${t.name})`;

/** The bottom line for a township. */
export function twVerdict(t: TwTownship, since: string, recent: string, pfasFrom: string): Verdict {
	const level: Tone = t.status;
	const reasons: string[] = [];
	const gaps: string[] = [];
	const failed = t.failed ?? [];

	for (const f of failed.filter((x) => x.open).slice(0, 4)) {
		reasons.push(
			`${pname(f.name, f.item)}: the latest sample supplied by ${f.plant}, on ${date(f.date)}, measured ${result(f.rq, f.unit)} against a standard of ${limit(f.lim, f.unit)}. No later sample from that plant has passed this test.` +
				(f.grp === 'lead' ? ' Lead at the tap often comes from a building’s own pipes, so one sample describes one tap.' : '')
		);
	}
	if (t.n_over && t.past_names?.length) {
		reasons.push(`Outside a health-based standard earlier in the period (${list(t.past_names)}); later samples from the same plant passed.`);
	}
	if (t.n_pfas_over) {
		reasons.push(`A PFAS sum was over the standard that applies from ${month(pfasFrom)} (${t.n_pfas_over} ${plural(t.n_pfas_over, 'result')}). Until then an exceedance obliges the supplier to file an improvement plan.`);
	}
	if (t.n_ind_recent) {
		reasons.push(`An indicator was outside its standard since ${recent} (${list(t.ind_names)}). Indicators concern taste, appearance or how well treatment works; they are not health limits.`);
	}
	if (t.n_flag_only) {
		reasons.push(`The Ministry marked ${t.n_flag_only} ${plural(t.n_flag_only, 'sample')} as failing, but the failing result is not in the published rows.`);
	}
	if (level === 'ok') reasons.push(`Sampled ${t.n_samples ?? 0} times since ${since}; every result met the standards.`);
	if (level === 'unknown')
		reasons.push(
			t.n_samples
				? `${t.n_samples} official ${plural(t.n_samples, 'sample')} since ${since}, but none was tested for a health-based parameter (only indicators such as chlorine or pH).`
				: `No official tap-water sample from this township since ${since} is in the published data.`
		);

	const tested = new Set((t.cards ?? []).map((c) => c.grp));
	if (level !== 'unknown') {
		if (!tested.has('lead')) gaps.push(`no lead result since ${since}`);
		if (!tested.has('pfas')) gaps.push(`no PFAS result since ${since}`);
		if (!tested.has('arsenic')) gaps.push(`no arsenic result since ${since}`);
	}

	const summary =
		level === 'act'
			? 'In the official monthly inspections, the most recent test of at least one health-based standard for a plant supplying this township failed. This is a test result, not a legal violation: the local environmental agency follows up with the supplier, so check its notices and the supplier’s.'
			: level === 'watch'
				? 'The official inspections found something in the last few years: later samples passed, or it was an indicator rather than a health limit. It is not necessarily a problem today; the details are below.'
				: level === 'ok'
					? 'Nothing in the official inspection results points to a problem. That reflects what was sampled, not a guarantee about your own tap.'
					: 'There are no recent official results for health-based parameters in this township. That is not the same as clean water.';
	return { level, title: TW_TITLE[t.status], summary, reasons, gaps };
}

/** One sentence per card. */
export function cardLine(c: TwCard, since: string, recent: string): string {
	if (c.state === 'act') return 'The latest test at one of the supplying plants failed the standard and nothing has passed since.';
	if (c.grp === 'indicators') {
		return c.state === 'watch'
			? `Outside a standard since ${recent}${c.over_names?.length ? `: ${list(c.over_names)}` : ''}.`
			: `${c.n_params} ${plural(c.n_params, 'indicator')} in ${c.n} ${plural(c.n, 'sample')} since ${since}; ${c.n_over ? `${c.n_over} outside the standard before ${recent}, none since` : 'all within the standards'}.`;
	}
	if (c.state === 'watch') {
		if (c.grp === 'pfas') return `Over the standard ${c.n_over} ${plural(c.n_over ?? 0, 'time')}; the standard applies from July 2027.`;
		return `Failed ${c.n_over} ${plural(c.n_over ?? 0, 'time')} since ${since}${c.last_over ? `, last on ${date(c.last_over)}` : ''}; later samples from the same plant passed.`;
	}
	const what = c.n_params > 1 ? `${c.n_params} parameters` : 'Tested';
	return c.n_params > 1
		? `${what} tested in ${c.n} ${plural(c.n, 'sample')} since ${since}; all met the standards.`
		: `Tested in ${c.n} ${plural(c.n, 'sample')} since ${since}; all met the standard.`;
}

// Official national sources.
export const MOENV = 'https://www.moenv.gov.tw/';
export const MOENV_WATER = 'https://water.moenv.gov.tw/';
export const MOENV_DATA = 'https://data.moenv.gov.tw/dataset/detail/DWS_P_28';
export const MOENV_PFAS = 'https://water.moenv.gov.tw/public/CHT/wsr_1/WManage/PFAS.aspx';
export const STANDARDS = 'https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=O0040019';
export const TWC = 'https://www.water.gov.tw/';
export const TAIPEI_WATER = 'https://www.water.gov.taipei/';
