// Uruguay: types and wording for the /uy pages. The status level comes from the
// pipeline (pipeline/sql/intl/uy/03_town_summary.sql); this file only words it.
import { num, plural } from '$lib/format';
import type { Tone, Verdict } from '$lib/status';

export type UyStatus = 'act' | 'watch' | 'ok' | 'unknown';
export type UyParam = 'ecoli' | 'coliforms' | 'turbidity' | 'ph' | 'colour' | 'odour';

export interface UySource {
	name: string; publisher: string; url: string; licence: string; licence_url: string;
	attribution: string; retrieved: string;
}

export interface UyParamInfo {
	param: UyParam; label: string; label_es: string; grp: 'bacteria' | 'appearance';
	unit: string; lim: string; lim_es: string; lim_source: string;
}

export interface UyMeta {
	country: 'uy'; name: string; built: string; data_through: string; window_start: string;
	/** Quarter labels, e.g. "2025 Q4". */
	quarter_last: string; quarter_window: string; quarter_recent: string; quarter_first: string;
	unit: string; units: string; status_rule: string; sources: UySource[];
	standard: { name: string; url: string; annex_url: string };
	params: UyParamInfo[];
	counts: { towns: number; departments: number; samples: number; results: number; implausible?: number;
		status_act?: number; status_watch?: number; status_ok?: number; status_unknown?: number };
	departments: { name: string; towns: { id: string; name: string; status: UyStatus }[] }[];
}

/** One parameter on a town page. Missing keys mean null/false/0. Quarters are labels like "2025 Q4". */
export interface UyCard extends UyParamInfo {
	state: UyStatus;
	n_window?: number; n_over_window?: number; n_recent?: number; n_over_recent?: number;
	/** The town's latest quarter with a result for this parameter, and that quarter's figures. */
	last?: string; n_last?: number; n_over_last?: number;
	max_last?: number; min_last?: number; median_last?: number;
	last_over?: string; n_implausible?: number;
}

export interface UyQuarter {
	q: string; samples: number;
	ecoli_n?: number; ecoli_over?: number; coliforms_n?: number; coliforms_over?: number;
	turbidity_n?: number; turbidity_over?: number; ph_n?: number; ph_over?: number;
	colour_n?: number; colour_over?: number; odour_n?: number; odour_over?: number;
}

export interface UyTown {
	id: string; name: string; loc_ose: string; dept: string; dept_ose?: string; status: UyStatus;
	n_samples?: number; n_samples_window?: number; first?: string; last?: string; labs?: string[];
	ecoli_recent?: number; ecoli_over_latest?: number; ecoli_over_earlier?: number;
	ecoli_last_over?: string; ecoli_last?: string;
	coliforms_recent?: number; coliforms_over_recent?: number; appearance_over_recent?: number;
	cards?: UyCard[];
	quarters?: UyQuarter[];
	nearby?: { id: string; name: string; status: UyStatus }[];
}

export interface UySearchItem { id: string; name: string; kind: 'town'; sub?: string }

export const UY_TITLE: Record<UyStatus, string> = {
	act: 'Needs attention',
	watch: 'Worth knowing',
	ok: 'No concerns on record',
	unknown: 'No recent tests'
};

export const PARAM_ORDER: UyParam[] = ['ecoli', 'coliforms', 'turbidity', 'ph', 'colour', 'odour'];

/** Official sources only. */
export const LINKS = {
	ose: 'https://www.ose.com.uy/',
	oseQuality: 'https://www.ose.com.uy/observatorio/calidad-de-agua',
	oseWater: 'https://www.ose.com.uy/agua-y-saneamiento/agua/agua-potable/calidad-del-agua',
	oseContact: 'https://www.ose.com.uy/clientes/canales-de-atencion/canales-de-atencion',
	ursea: 'https://www.gub.uy/unidad-reguladora-servicios-energia-agua/',
	msp: 'https://www.gub.uy/ministerio-salud-publica/'
};

/** Numbers as published, with a decimal point. */
const n1 = (x: number | undefined): string => (x == null ? '' : String(x));

/** The headline line of a card: what the latest quarter showed. */
export function cardValue(c: UyCard): string {
	const n = c.n_last ?? 0;
	if (c.param === 'ecoli' || c.param === 'coliforms')
		return `${c.n_over_last ? `Found in ${num(c.n_over_last)}` : 'Absent in all'} of ${num(n)} ${plural(n, 'sample')}`;
	if (c.param === 'odour')
		return c.n_over_last ? `Unusual in ${num(c.n_over_last)} of ${num(n)} ${plural(n, 'sample')}` : `Normal in all ${num(n)} ${plural(n, 'sample')}`;
	if (c.param === 'ph') return `${n1(c.min_last)} to ${n1(c.max_last)} (median ${n1(c.median_last)})`;
	const u = c.unit ? ` ${c.unit}` : '';
	if (c.max_last == null) return `All below the lab’s reporting limit`;
	return `Highest ${n1(c.max_last)}${u}, median ${n1(c.median_last)}${u}`;
}

/** One sentence per card, about the recent four quarters and the window. */
export function cardLine(c: UyCard, m: UyMeta): string {
	if (c.state === 'unknown')
		return c.n_window
			? `No result since ${m.quarter_recent}; ${num(c.n_window)} in earlier quarters since ${m.quarter_window}.`
			: `OSE’s file has no ${c.label.toLowerCase()} result for this town since ${m.quarter_window}. Not tested is not the same as within the limit.`;
	const recent = `${num(c.n_recent ?? 0)} ${plural(c.n_recent ?? 0, 'result')} since ${m.quarter_recent}`;
	if (c.param === 'ecoli') {
		if (c.state === 'act') return `Found in the latest quarter (${m.quarter_last}). The file has no dates within a quarter, so it cannot show whether later samples were clear.`;
		if (c.state === 'watch') return `Found ${num(c.n_over_window ?? 0)} ${plural(c.n_over_window ?? 0, 'time')} since ${m.quarter_window}, last in ${c.last_over}; not in ${m.quarter_last}.`;
		return `Absent in every sample since ${m.quarter_window} (${recent}).`;
	}
	if (c.n_over_recent)
		return `Outside the limit in ${num(c.n_over_recent)} of ${recent}${c.last_over ? `, last in ${c.last_over}` : ''}.`;
	return `Within the limit in all ${recent}${c.n_over_window ? `; ${num(c.n_over_window)} outside it earlier since ${m.quarter_window}` : ''}.`;
}

/** The bottom line for a town. */
export function uyVerdict(t: UyTown, m: UyMeta): Verdict {
	const level: Tone = t.status;
	const reasons: string[] = [];
	const card = (p: UyParam) => t.cards?.find((c) => c.param === p);
	const ec = card('ecoli');
	const tc = card('coliforms');

	if (t.ecoli_over_latest)
		reasons.push(`E. coli was found in ${num(t.ecoli_over_latest)} of ${num(ec?.n_last ?? 0)} samples OSE tested in ${m.quarter_last}, the latest quarter in the file. OSE describes E. coli as a bacterium that indicates contamination. The file gives no dates within a quarter, so it cannot show whether later samples were clear.`);
	if (t.ecoli_over_earlier)
		reasons.push(`E. coli was found in ${num(t.ecoli_over_earlier)} ${plural(t.ecoli_over_earlier, 'sample')} in earlier quarters since ${m.quarter_window}${t.ecoli_last_over && !t.ecoli_over_latest ? `, most recently in ${t.ecoli_last_over}` : ''}.`);
	if (t.coliforms_over_recent)
		reasons.push(`Total coliform bacteria were found in ${num(t.coliforms_over_recent)} of ${num(tc?.n_recent ?? 0)} samples since ${m.quarter_recent}. OSE describes them as indicators of how well treatment works and of the condition of the distribution pipes.`);
	if (level === 'ok')
		reasons.push(`E. coli was absent in all ${num(ec?.n_window ?? 0)} samples since ${m.quarter_window}, and total coliforms in all ${num(tc?.n_recent ?? 0)} since ${m.quarter_recent}.`);
	if (level === 'unknown')
		reasons.push(ec?.n_window
			? `OSE’s file has no E. coli result for this town since ${m.quarter_recent} (the last was in ${ec.last}).`
			: `OSE’s file has no bacteria results for this town. Its turbidity, pH, colour and odour results are below, but they cannot decide the bottom line.`);
	if (t.appearance_over_recent)
		reasons.push(`Turbidity, pH, colour or odour were outside their limits in ${num(t.appearance_over_recent)} ${plural(t.appearance_over_recent, 'result')} since ${m.quarter_recent}; these do not change the bottom line (see the cards below).`);

	const summary =
		level === 'act'
			? 'OSE’s latest quarterly results include a sample with E. coli. This is a test result, not a legal violation, and one sample describes one point in the network at one time. OSE and the health ministry decide whether any advice is needed, so check OSE’s notices.'
			: level === 'watch'
				? 'OSE’s tests found bacteria in some samples in the last few years, but not E. coli in the latest quarter. It is not necessarily a problem today; the details are below.'
				: level === 'ok'
					? 'Nothing in OSE’s bacteria results points to a problem. That reflects what was tested — bacteria and appearance only — not a guarantee about your own tap.'
					: 'There are no recent bacteria results for this town in OSE’s open data. That is not the same as clean water.';
	const gaps = ['chemicals (including nitrate and arsenic)', 'lead', 'PFAS', 'disinfection by-products', 'water quality inside buildings'];
	return { level, title: UY_TITLE[t.status], summary, reasons, gaps };
}
