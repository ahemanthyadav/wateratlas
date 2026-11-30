// Denmark (GEUS Jupiter): shapes of /v1/intl/dk/ files and the wording of the bottom line.
// The level itself comes from the pipeline (pipeline/sql/intl/dk/03_waterworks_summary.sql);
// this file only puts it into words. Missing keys mean null / false / empty.
import type { Tone, Verdict } from '$lib/status';
import { monthYear } from '$lib/format';

export type DkStatus = 'act' | 'watch' | 'ok' | 'unknown';

export interface DkSource {
	name: string;
	publisher: string;
	url: string;
	licence: string;
	licence_url?: string;
	attribution: string;
	retrieved: string;
	metadata_url?: string;
}

export interface DkMuniRow {
	code: number;
	name: string;
	region?: string;
	n: number;
	act: number;
	watch: number;
	ok: number;
	unknown: number;
}

export interface DkMeta {
	country: 'dk';
	name: string;
	built: string;
	data_through: string;
	extract_date: string;
	window_start: string;
	recent_start: string;
	/** Latest PFAS sum result anywhere in the data (GEUS's sums stopped being filled in 2024). */
	pfas_sum_through?: string;
	unit: string;
	units: string;
	status_rule: string;
	sources: DkSource[];
	counts: Record<string, number>;
	municipalities: DkMuniRow[];
}

export interface DkSearchItem {
	id: string;
	name: string;
	kind: 'municipality' | 'waterworks';
	sub?: string;
}

/** GEUS's own verdict on the latest sample. */
export type GStatus = 'over' | 'over_before' | 'found' | 'found_before' | 'none';

export interface DkRow {
	src: 'substance' | 'group';
	key: string;
	en: string;
	da: string;
	cls: 'health' | 'national' | 'indicator' | 'other';
	eff_cls: 'health' | 'national' | 'indicator' | 'other';
	lim_text?: string;
	value?: number;
	unit?: string;
	date?: string;
	peak_date?: string;
	peak_value?: number;
	gstatus: GStatus;
	level?: DkStatus;
	why?: 'over' | 'over_old' | 'over_before' | 'over_national' | 'over_indicator';
	series_url?: string;
}

export interface DkCard {
	key: string;
	level?: DkStatus;
	rows?: DkRow[];
}

export interface DkLead {
	value: number;
	date: string;
	site: 'outlet' | 'network' | 'tap' | 'tap_flushed' | 'unspecified';
	n: number;
	n_over: number;
	below_detection?: boolean;
	max_value?: number;
}

export interface DkWaterworks {
	id: string;
	name: string;
	type?: 'public' | 'private';
	muni: { code: number; name: string };
	region?: string;
	water?: string;
	m3?: number;
	m3_year?: number;
	permit_m3?: number;
	control?: string;
	geus_url?: string;
	www?: string;
	status: DkStatus;
	act?: string[];
	old?: string[];
	past?: string[];
	national?: string[];
	indicator?: string[];
	n_health: number;
	n_tested: number;
	last?: string;
	last_health?: string;
	pfas_tested?: boolean;
	pfas_last?: string;
	cards: DkCard[];
	lead?: DkLead;
	others?: DkRow[];
}

export interface DkBrief {
	id: string;
	name: string;
	status: DkStatus;
	type?: 'public' | 'private';
	m3?: number;
	last?: string;
	act?: string[];
	watch?: string[];
}

export interface DkMunicipality {
	code: number;
	name: string;
	region?: string;
	n_waterworks: number;
	n_act: number;
	n_watch: number;
	n_ok: number;
	n_unknown: number;
	abstraction_m3?: number;
	n_other_plants: number;
	waterworks?: DkBrief[];
}

export const DK_TITLE: Record<DkStatus, string> = {
	act: 'Needs attention',
	watch: 'Worth knowing',
	ok: 'No concerns on record',
	unknown: 'No recent tests'
};

export const DK_SHORT: Record<DkStatus, string> = {
	act: 'Needs attention',
	watch: 'Worth knowing',
	ok: 'No concerns',
	unknown: 'No recent tests'
};

export const TYPE_LABEL: Record<string, string> = {
	public: 'Public waterworks (offentlig fælles vandforsyning)',
	private: 'Private waterworks, usually owned by its consumers (privat fælles vandforsyning)'
};

export const CARD_TITLE: Record<string, { en: string; da: string }> = {
	ecoli: { en: 'E. coli', da: 'E. coli' },
	nitrate: { en: 'Nitrate', da: 'Nitrat' },
	pfas: { en: 'PFAS', da: 'PFAS' },
	pesticides: { en: 'Pesticides', da: 'Pesticider' },
	arsenic: { en: 'Arsenic', da: 'Arsen' },
	nickel: { en: 'Nickel', da: 'Nikkel' },
	fluoride: { en: 'Fluoride', da: 'Fluorid' },
	solvents: { en: 'Chlorinated solvents', da: 'Klorerede opløsningsmidler' },
	tfa: { en: 'TFA', da: 'Trifluoreddikesyre' },
	coliforms: { en: 'Coliform bacteria', da: 'Coliforme bakterier' }
};

export const GSTATUS_TEXT: Record<GStatus, string> = {
	over: 'latest sample over the limit',
	over_before: 'found below the limit; an earlier sample was over it',
	found: 'found, below the limit',
	found_before: 'not found in the latest sample; found earlier',
	none: 'not found'
};

export const CLASS_TEXT: Record<string, string> = {
	health: 'health-based limit',
	national: 'Danish precautionary limit',
	indicator: 'indicator (quality signal, not a health limit)',
	other: 'no legal limit'
};

export const SITE_TEXT: Record<DkLead['site'], string> = {
	outlet: 'at the waterworks outlet',
	network: 'in the pipe network',
	tap: 'at a consumer’s tap, without first running the water',
	tap_flushed: 'at a consumer’s tap, after running the water',
	unspecified: 'sampling point not stated'
};

export const LINKS = {
	geusCheck: 'https://www.geus.dk/produkter-ydelser-og-faciliteter/data-og-kort/national-boringsdatabase-jupiter/tjek-din-vandkvalitet',
	mstDrinking: 'https://mst.dk/erhverv/rent-miljoe-og-sikker-forsyning/vandforsyning/drikkevand',
	law: 'https://www.retsinformation.dk/eli/lta/2025/1272'
};

// "Chloroform (…)" -> "chloroform (…)" mid-sentence; leaves "E. coli", "PFAS", "TFA" alone.
const lc = (s: string): string => (/^[A-Z][a-z]/.test(s) ? s[0].toLowerCase() + s.slice(1) : s);
const listText = (xs: string[], max = 3): string =>
	xs.slice(0, max).map(lc).join(', ') + (xs.length > max ? ` and ${xs.length - max} more` : '');

/** Value with unit, or "not found" when the latest sample found nothing. */
export function valueText(r: { value?: number; unit?: string; gstatus?: GStatus }): string {
	const notFound = r.gstatus === 'none' || r.gstatus === 'found_before';
	if (r.value == null || (r.value === 0 && notFound)) return notFound ? 'not found' : 'no value given';
	const v = Math.abs(r.value) < 0.01 && r.value !== 0 ? r.value.toPrecision(2) : String(+r.value.toFixed(3));
	return `${v} ${r.unit ?? ''}`.trim();
}

/** The bottom line for a waterworks, in words. */
export function dkVerdict(w: DkWaterworks, since: string): Verdict {
	const level: Tone = w.status;
	const reasons: string[] = [];
	const gaps: string[] = [];
	const sinceText = monthYear(since);
	if (w.act?.length) reasons.push(`The latest sample of ${listText(w.act)} was over the legal limit, and no passing sample has been reported since. A test result, not a legal violation.`);
	if (w.old?.length) reasons.push(`The last test of ${listText(w.old)} was over the limit, but it is more than five years old and nothing newer is on record.`);
	if (w.past?.length) reasons.push(`${listText(w.past)}: over the limit in a sample since ${sinceText}; later samples were below it.`);
	if (w.national?.length) reasons.push(`${listText(w.national)}: over a limit Denmark sets as a precaution (not an EU health limit).`);
	if (w.indicator?.length) reasons.push(`${listText(w.indicator)}: over an indicator limit in the last 12 months. Indicators signal water-quality or treatment problems; they are not health limits.`);
	if (!reasons.length && level === 'ok') reasons.push(`${w.n_health} health-based ${w.n_health === 1 ? 'substance' : 'substances and groups'} tested since ${sinceText}; the latest result of each met its limit.`);
	if (level === 'unknown') reasons.push(`No health-based test since ${sinceText} is on record${w.last ? `; the latest sample of any kind is from ${monthYear(w.last)}` : ''}.`);
	if (!w.pfas_tested) gaps.push('no PFAS sum result in the last five years');
	if (!w.lead) gaps.push('no lead result in the last five years');
	gaps.push('which addresses this waterworks supplies');
	const summary =
		level === 'act'
			? 'A recent test result is over a health-based limit. The municipality decides what the waterworks must do; read the details below.'
			: level === 'watch'
				? 'The record shows a finding worth knowing about. It is not necessarily a problem today; the details are below.'
				: level === 'ok'
					? 'Nothing in the reported test results points to a problem. That reflects what was tested and reported, not a guarantee about your own tap.'
					: 'There is nothing recent to go on. This is not the same as “no concerns”.';
	return { level, title: DK_TITLE[w.status], summary, reasons, gaps };
}
