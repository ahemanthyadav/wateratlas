// India: types and wording for the district groundwater atlas (/in).
// Shapes mirror pipeline/intl/in_.py export(). As everywhere under /v1/, a missing key
// means null/false; zero is kept. A missing `permissible` means IS 10500 allows
// "No relaxation" beyond the acceptable limit.

export type ParamKey = 'arsenic' | 'fluoride' | 'nitrate' | 'uranium' | 'iron' | 'tds';

export interface Limit {
	key: ParamKey;
	name: string;
	unit: string;
	acceptable: number;
	permissible?: number;
	ref: string;
	map_year?: number;
}

export interface Source {
	name: string;
	publisher: string;
	url: string;
	licence: string;
	licence_url: string;
	attribution?: string;
	retrieved: string;
	files?: { year: number; url: string; official_url?: boolean; vintage?: string }[];
}

export interface InMeta {
	country: 'in';
	name: string;
	built: string;
	data_through: string;
	unit: string;
	units: string;
	status_rule: string;
	sources: Source[];
	limits: Limit[];
	national: { param: ParamKey; year: number; n_tested: number; n_over: number; pct: number; districts_over?: number }[];
	counts: {
		districts: number; states: number; wells: number; matched_point: number; matched_name: number;
		unmatched: number; match_pct: number; point_name_agree_pct?: number;
	};
	mirrored?: boolean;
}

export interface YearFigure {
	year: number;
	n_tested: number;
	n_over: number;
	n_over_acc?: number;
	pct: number;
	max?: number;
	n_nd?: number;
	state_pct?: number;
	state_n?: number;
	india_pct?: number;
}

export interface DistrictParam extends Limit {
	years?: YearFigure[];
	/** Latest year in which this state's column was printed as all zeros (treated as not analysed). */
	zeros_year?: number;
}

export interface DistrictFile {
	code: string;
	name: string;
	state: string;
	state_code: string;
	wells?: number;
	wells_year?: number;
	params: DistrictParam[];
}

export interface SearchItem {
	id: string;
	name: string;
	kind: 'district' | 'state';
	sub: string;
}

/** Feature properties in districts.geojson. */
export interface DistrictProps {
	code: string;
	name: string;
	st: string;
	page?: boolean;
	[k: string]: string | number | boolean | undefined;
}

// Same light-to-dark ramp and "no data" grey as the US map (src/lib/layers.ts).
export const NODATA = '#d9dcd8';
export const RAMP = ['#eef3ee', '#fde3b8', '#f9b469', '#ea7a3a', '#b8351c'];
export const STOPS = [0.0001, 10, 25, 50];
export const RAMP_LABELS = ['None of the wells tested', 'Up to 10%', '10 – 25%', '25 – 50%', 'More than 50%'];

/** Short name used in the metric selector. */
export const SHORT: Record<ParamKey, string> = {
	arsenic: 'Arsenic', fluoride: 'Fluoride', nitrate: 'Nitrate', uranium: 'Uranium', iron: 'Iron', tds: 'Salinity'
};

/** Values are in mg/L; arsenic and uranium also read better in micrograms per litre (ppb). */
export function fmt(v: number | undefined, key: ParamKey): string {
	if (v == null) return '–';
	if (key === 'arsenic' || key === 'uranium') return `${round(v * 1000)} µg/L`;
	return `${round(v)} mg/L`;
}

function round(v: number): string {
	if (v >= 100) return Math.round(v).toLocaleString('en-IN');
	if (v >= 10) return (Math.round(v * 10) / 10).toString();
	return (Math.round(v * 100) / 100).toString();
}

/** The limit a well is counted against: permissible if the standard relaxes it, else acceptable. */
export const rejectLimit = (l: Limit): number => l.permissible ?? l.acceptable;

export function limitText(l: Limit): string {
	return l.permissible != null
		? `acceptable ${fmt(l.acceptable, l.key)}; up to ${fmt(l.permissible, l.key)} tolerated where there is no other source`
		: `${fmt(l.acceptable, l.key)}, with no relaxation`;
}

export const pctText = (p: number): string => (p > 0 && p < 1 ? '<1' : String(Math.round(p))) + '%';

export const LINKS = {
	cgwb: 'https://cgwb.gov.in/en/ground-water-quality',
	jjm: 'https://jaljeevanmission.gov.in/',
	jjmVillage: 'https://ejalshakti.gov.in/jjm/Citizen_corner/villageinformation.aspx',
	bis: 'https://www.bis.gov.in/other/DrinWatIS10500.pdf',
	labs: 'https://www.pib.gov.in/PressReleasePage.aspx?PRID=1843385',
	notBinding: 'https://www.pib.gov.in/PressReleaseIframePage.aspx?PRID=1806713'
};
