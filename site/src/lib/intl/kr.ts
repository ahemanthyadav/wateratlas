// South Korea (K-water legal tests at treatment plants): shapes of /v1/intl/kr/ files and
// the wording of the bottom line. The level itself comes from the pipeline
// (pipeline/sql/intl/kr/03_plant_summary.sql); this file only puts it into words.
// Missing keys mean null / false / empty.
import type { Verdict } from '$lib/status';
import { monthYear } from '$lib/format';

export type KrStatus = 'act' | 'watch' | 'ok' | 'unknown';

export interface KrSource {
	name: string;
	publisher: string;
	url: string;
	licence: string;
	licence_url?: string;
	attribution: string;
	retrieved: string;
}

export interface KrAreaRow {
	id: string;
	en: string;
	ko: string;
	province: string;
	whole?: boolean;
	n: number;
	kwater?: number;
	act?: number;
	watch?: number;
	ok?: number;
	unknown?: number;
}

export interface KrBrief {
	id: string;
	name: string;
	en: string;
	status: KrStatus;
	kwater?: boolean;
	capacity?: number;
	source?: string;
	last?: string;
	act?: string[];
	watch?: string[];
}

export interface KrMeta {
	country: 'kr';
	name: string;
	built: string;
	data_through: string;
	window_start: string;
	file_start: string;
	unit: string;
	units: string;
	status_rule: string;
	sources: KrSource[];
	counts: Record<string, number>;
	areas: KrAreaRow[];
	unplaced?: KrBrief[];
	findings?: { en: string; cls: 'health' | 'indicator'; results: number; plants: number }[];
}

export interface KrSearchItem {
	id: string;
	name: string;
	ko?: string;
	kind: 'area' | 'plant';
	sub?: string;
}

export type KrKind = 'max' | 'max_groundwater' | 'range' | 'absent' | 'text';

export interface KrRow {
	key: string;
	en: string;
	ko: string;
	unit?: string;
	lim?: number;
	lim_lo?: number;
	kind: KrKind;
	cls: 'health' | 'indicator';
	law: string;
	/** False (missing) only for uranium at plants that do not use groundwater. */
	applies?: boolean;
	value?: number;
	text?: string;
	date: string;
	max?: number;
	max_date?: string;
	n: number;
	n_over?: number;
	n_found?: number;
	over_date?: string;
	over_value?: number;
	over_text?: string;
	level: 'act' | 'watch' | 'ok';
}

export interface KrCard {
	key: string;
	/** Missing: measured, but no limit applies to this plant. */
	level?: KrStatus;
	rows?: KrRow[];
}

export interface KrFailed {
	date: string;
	key: string;
	en: string;
	value?: number;
	text?: string;
	unit?: string;
	lim?: number;
	lim_lo?: number;
	kind: KrKind;
	cls: 'health' | 'indicator';
}

export interface KrPlant {
	id: string;
	name: string;
	en: string;
	supplier: string;
	supplier_en: string;
	kwater?: boolean;
	area?: { id: string; en: string; ko: string; province: string; province_ko: string; whole?: boolean };
	location?: string;
	location_area?: { id: string; en: string; province: string };
	source?: string;
	source_ko?: string;
	capacity?: number;
	status: KrStatus;
	act?: string[];
	past?: string[];
	indicator?: string[];
	n_health: number;
	n_params: number;
	n_samples: number;
	first?: string;
	last?: string;
	last_health?: string;
	cards: KrCard[];
	failed?: KrFailed[];
}

export interface KrArea {
	id: string;
	en: string;
	ko: string;
	province: string;
	province_ko: string;
	whole?: boolean;
	n_plants: number;
	n_local: number;
	n_kwater: number;
	n_act: number;
	n_watch: number;
	n_ok: number;
	n_unknown: number;
	capacity_local?: number;
	worst: KrStatus;
	plants?: KrBrief[];
}

export const KR_TITLE: Record<KrStatus, string> = {
	act: 'Needs attention',
	watch: 'Worth knowing',
	ok: 'No concerns on record',
	unknown: 'No recent tests'
};

export const CARD_TITLE: Record<string, { en: string; ko: string }> = {
	microbes: { en: 'Bacteria', ko: '미생물' },
	lead: { en: 'Lead', ko: '납' },
	nitrate: { en: 'Nitrate and ammonia', ko: '질산성 질소 · 암모니아성 질소' },
	arsenic: { en: 'Arsenic', ko: '비소' },
	uranium: { en: 'Uranium', ko: '우라늄' },
	fluoride: { en: 'Fluoride', ko: '불소' },
	metals: { en: 'Other metals and inorganics', ko: '기타 무기물질' },
	pesticides: { en: 'Pesticides', ko: '농약' },
	solvents: { en: 'Solvents and industrial chemicals', ko: '유기물질' },
	dbp: { en: 'Disinfection by-products', ko: '소독부산물' },
	chlorine: { en: 'Residual chlorine', ko: '잔류염소' },
	aesthetic: { en: 'Taste, colour and appearance', ko: '심미적 영향물질' }
};

export const CLASS_TEXT = {
	health: 'health-based limit',
	indicator: 'indicator (taste, appearance or treatment signal, not a health limit)'
};

export const LINKS = {
	waternow: 'https://www.waternow.go.kr/web/tapWaterData',
	ilovewater: 'https://ilovewater.or.kr',
	kwater: 'https://www.kwater.or.kr',
	law: 'https://www.law.go.kr/LSW/lsInfoR.do?lsiSeq=278905',
	dataset: 'https://www.data.go.kr/data/15093930/fileData.do'
};

const fmt = (v: number): string => (Math.abs(v) < 0.01 && v !== 0 ? String(+v.toPrecision(2)) : String(+v.toFixed(4)));

/** The legal limit as a phrase, e.g. "not over 0.01 mg/L", "pH 5.8–8.5", "not detected in 100 mL". */
export function limitText(r: Pick<KrRow, 'kind' | 'lim' | 'lim_lo' | 'unit' | 'key'>): string {
	if (r.kind === 'absent') return 'not detected in 100 mL';
	if (r.kind === 'text') return 'no odour or taste other than from disinfection';
	if (r.kind === 'range') return `pH ${r.lim_lo}–${r.lim}`;
	if (r.lim == null) return 'no limit';
	return `not over ${fmt(r.lim)} ${r.unit ?? ''}`.trim();
}

/** A result in words: "0.003 mg/L", "not detected", "reported as 0". */
export function valueText(r: { kind: KrKind; value?: number; text?: string; unit?: string; key?: string }): string {
	if (r.kind === 'absent') return r.text === '검출' ? 'detected' : r.text === '불검출' ? 'not detected' : (r.text ?? '—');
	if (r.kind === 'text') return r.text === '부적합' ? 'unsuitable' : r.text === '적합' ? 'suitable' : (r.text ?? '—');
	if (r.value == null) return r.text ?? '—';
	if (r.value === 0 && r.key !== 'ph') return `0 ${r.unit ?? ''}`.trim();
	return r.key === 'ph' ? `pH ${fmt(r.value)}` : `${fmt(r.value)} ${r.unit ?? ''}`.trim();
}

// "Lead" -> "lead" mid-sentence; leaves "E. coli / …" alone.
const lc = (s: string): string => (/^[A-Z][a-z]/.test(s) && !s.startsWith('E. ') ? s[0].toLowerCase() + s.slice(1) : s);
const listText = (xs: string[], max = 3): string =>
	xs.slice(0, max).map(lc).join(', ') + (xs.length > max ? ` and ${xs.length - max} more` : '');
const cap = (s: string): string => s[0].toUpperCase() + s.slice(1);

/** The bottom line for a treatment plant, in words. */
export function krVerdict(p: KrPlant, m: Pick<KrMeta, 'window_start' | 'data_through'>): Verdict {
	const reasons: string[] = [];
	const gaps: string[] = [];
	const since = monthYear(m.window_start);
	const until = monthYear(m.data_through);
	if (p.act?.length) reasons.push(`The latest test of ${listText(p.act)} at the plant was over the legal limit, and no passing result has been reported since. A test result, not a legal violation.`);
	if (p.past?.length) reasons.push(`${cap(listText(p.past))}: over the limit in a test between ${since} and ${until}; later tests met it.`);
	if (p.indicator?.length) reasons.push(`${cap(listText(p.indicator))}: over an indicator limit at least once between ${since} and ${until}. Indicators signal taste, appearance or treatment problems; they are not health limits.`);
	if (!reasons.length && p.status === 'ok') reasons.push(`${p.n_health} health-based parameters, including lead, arsenic, nitrate and E. coli, were tested at the plant between ${since} and ${until} (${p.n_samples} monthly ${p.n_samples === 1 ? 'test' : 'tests'}); every result met its limit.`);
	if (p.status === 'unknown') reasons.push(`No health-based test between ${since} and ${until} is on record.`);
	reasons.push('These are samples of treated water leaving the plant. Pipes between the plant and your tap, including lead pipes and building water tanks, are not reflected.');
	gaps.push('the water at your tap');
	gaps.push('which addresses this plant supplies');
	gaps.push('PFAS (Korea has no legal limit and they are not in the file)');
	const summary =
		p.status === 'act'
			? 'A recent result at the plant is over a health-based limit. The local government decides what must be done; read the details below.'
			: p.status === 'watch'
				? 'The record shows a finding worth knowing about. It is not necessarily a problem today; the details are below.'
				: p.status === 'ok'
					? 'Nothing in the plant’s legal tests points to a problem. That covers the water as it leaves the plant, not a guarantee about your own tap.'
					: 'There is nothing recent to go on. This is not the same as “no concerns”.';
	return { level: p.status, title: KR_TITLE[p.status], summary, reasons, gaps };
}
