// Brazil: types and wording for the /br pages. The status level comes from the
// pipeline (pipeline/sql/intl/br/07_system_summary.sql); this file only words it.
import { num, plural } from '$lib/format';
import type { Tone, Verdict } from '$lib/status';

export type BrStatus = 'act' | 'watch' | 'ok' | 'unknown';
export type BrGroup = 'bacteria' | 'lead' | 'arsenic' | 'nitrate' | 'fluoride' | 'pesticides' | 'byproducts' | 'other';
export type BrPoint = 'plant' | 'network' | 'building';

export interface BrSource {
	name: string; publisher: string; url: string; licence: string; licence_url: string;
	attribution: string; retrieved: string;
}

export interface BrMeta {
	country: 'br'; name: string; built: string; data_through: string; window_start: string;
	unit: string; units: string; status_rule: string; sources: BrSource[];
	counts: {
		systems: number; saa: number; sac: number; pages: number; municipios: number; municipios_with_systems: number;
		samples: number; results: number; monthly_tests: number;
		saa_act?: number; saa_watch?: number; saa_ok?: number; saa_unknown?: number;
		sac_act?: number; sac_watch?: number; sac_ok?: number; sac_unknown?: number;
		pop_act?: number; pop_watch?: number; pop_ok?: number; pop_unknown?: number;
	};
	states: { code: string; name: string; saa: number; act?: number; watch?: number; ok?: number; unknown?: number; sac?: number }[];
	act_drivers: { name: string; systems: number }[];
}

/** One parameter group on a system page. Missing keys mean null/false/0. */
export interface BrCard {
	grp: BrGroup;
	state: 'act' | 'watch' | 'ok';
	/** Samples tested, counting each sample in the operator's monthly counts. */
	n: number;
	/** Individual sample results (the rest are monthly counts). */
	n_samples?: number;
	/** Latest test: a sample result, or for a monthly count rq = "failed of analysed". */
	name?: string; rq?: string; value?: number; unit?: string; vmp?: number; date?: string; over?: boolean;
	monthly?: boolean; src?: 'controle' | 'vigilancia'; point?: BrPoint;
	n_over?: number; last_over?: string; over_names?: string[]; odd?: boolean; building_only?: boolean;
	/** Disinfection by-products: the 12-month average that decides compliance. */
	avg_name?: string; avg12?: number; avg_vmp?: number;
}

export interface BrFailed {
	date: string; name: string; rq?: string; unit?: string; vmp?: number; vmin?: number;
	src: 'controle' | 'vigilancia'; point: BrPoint; where?: string;
	health?: boolean; monthly?: boolean; open?: boolean; odd?: boolean; grp?: BrGroup;
}

export interface BrSystem {
	id: string; name: string; tipo: 'SAA' | 'SAC'; operator?: string; inst_short?: string;
	mun?: string; mun_name?: string; uf?: string; uf_name?: string; region?: string;
	pop?: number; n_mun?: number; reg_year?: number; registered?: boolean;
	filtration?: boolean; disinfection?: boolean; surface?: boolean; ground?: boolean;
	n_samples?: number; n_vig?: number; n_ctl?: number; n_months?: number; first_test?: string; last_test?: string;
	n_open?: number; n_over_lim?: number; last_over_lim?: string; past_names?: string[];
	n_building?: number; building_names?: string[]; n_coli_plant?: number;
	n_ind_recent?: number; ind_names?: string[]; odd?: boolean;
	status: BrStatus;
	municipios?: { code: string; name?: string; uf?: string; pop?: number }[];
	cards?: BrCard[];
	open?: { name: string; rq?: string; unit?: string; vmp?: number; date: string; grp?: BrGroup; monthly?: boolean; odd?: boolean }[];
	dbp?: { name: string; avg12: number; vmp: number; n: number }[];
	failed?: BrFailed[];
	indicators?: { name: string; n: number; n_over?: number; last_over?: string }[];
}

export interface BrMunicipio {
	code: string; name: string; uf: string; uf_name: string; region: string; pop?: number;
	n_sys: number; n_saa: number; n_sac: number; n_act: number; n_watch: number; n_ok: number; n_unknown: number;
	pop_served?: number; pop_act?: number; last_test?: string; worst?: BrStatus;
	systems?: { id: string; name: string; tipo: 'SAA' | 'SAC'; status: BrStatus; operator?: string; last?: string; pop?: number; page?: boolean }[];
}

export interface BrSearchItem { id: string; name: string; kind: 'municipio' | 'system'; sub?: string }

export const BR_TITLE: Record<BrStatus, string> = {
	act: 'Needs attention',
	watch: 'Worth knowing',
	ok: 'No concerns on record',
	unknown: 'No recent tests'
};

/** Card titles, in English with the Portuguese term SISAGUA uses. */
export const GROUPS: Record<BrGroup, { label: string; pt: string }> = {
	bacteria: { label: 'E. coli', pt: 'Escherichia coli' },
	lead: { label: 'Lead', pt: 'Chumbo' },
	arsenic: { label: 'Arsenic', pt: 'Arsênio' },
	nitrate: { label: 'Nitrate and nitrite', pt: 'Nitrato e nitrito (como N)' },
	fluoride: { label: 'Fluoride', pt: 'Fluoreto' },
	pesticides: { label: 'Pesticides', pt: 'Agrotóxicos' },
	byproducts: { label: 'Disinfection by-products', pt: 'Produtos secundários da desinfecção' },
	other: { label: 'Other health-based limits', pt: 'Outras substâncias' }
};

export const GROUP_ORDER: BrGroup[] = ['bacteria', 'lead', 'arsenic', 'nitrate', 'fluoride', 'pesticides', 'byproducts', 'other'];

// English names for the parameters seen most often; others keep their Portuguese name.
const EN: Record<string, string> = {
	'Escherichia coli': 'E. coli',
	'Coliformes totais': 'Total coliform bacteria',
	'Fluoreto': 'Fluoride',
	'Turbidez': 'Turbidity',
	'Cloro residual livre': 'Free chlorine',
	'Cor aparente': 'Colour',
	'Cor Aparente': 'Colour',
	'pH': 'pH',
	'Chumbo': 'Lead',
	'Arsênio': 'Arsenic',
	'Nitrato (como N)': 'Nitrate (as N)',
	'Nitrito (como N)': 'Nitrite (as N)',
	'Trihalometanos Total': 'Total trihalomethanes',
	'Ácidos Haloacéticos Total': 'Total haloacetic acids',
	'Ácidos haloacéticos total': 'Total haloacetic acids',
	'2, 4, 6 Triclorofenol': '2,4,6-Trichlorophenol',
	'Bromato': 'Bromate',
	'Clorato': 'Chlorate',
	'Clorito': 'Chlorite',
	'Cloreto de Vinila': 'Vinyl chloride',
	'Bário': 'Barium',
	'Mercúrio Total': 'Mercury',
	'Mercúrio': 'Mercury',
	'Cromo': 'Chromium',
	'Cádmio': 'Cadmium',
	'Urânio': 'Uranium',
	'Antimônio': 'Antimony',
	'Selênio': 'Selenium',
	'Cobre': 'Copper',
	'Níquel': 'Nickel',
	'Cianeto': 'Cyanide',
	'Benzeno': 'Benzene',
	'Tricloroeteno': 'Trichloroethene',
	'Tetracloroeteno': 'Tetrachloroethene',
	'Alumínio': 'Aluminium',
	'Ferro': 'Iron',
	'Manganês': 'Manganese',
	'Sódio': 'Sodium',
	'Dureza total': 'Hardness',
	'Sólidos Dissolvidos totais': 'Total dissolved solids',
	'Cloreto': 'Chloride',
	'Sulfato': 'Sulphate',
	'Zinco': 'Zinc',
	'Amônia (como N)': 'Ammonia (as N)',
	'Gosto e odor': 'Taste and odour',
	'Sulfeto de hidrogênio': 'Hydrogen sulphide',
	'Atividade alfa total': 'Gross alpha activity',
	'Atividade beta total': 'Gross beta activity'
};

/** "Lead (Chumbo)"; pesticide names are left in Portuguese. */
export function pname(pt: string | undefined): string {
	if (!pt) return '';
	const en = EN[pt];
	return !en ? pt : en.toLowerCase() === pt.toLowerCase() ? en : `${en} (${pt})`;
}

export const pnameEn = (pt: string | undefined): string => (pt ? (EN[pt] ?? pt) : '');

const dec = (x: number): string => x.toLocaleString('en-GB', { maximumSignificantDigits: 4 });

/** The legal limit as a phrase. */
export function limit(vmp: number | undefined, unit: string | undefined, name?: string, vmin?: number): string {
	if (name === 'Escherichia coli' || name === 'Coliformes totais') return 'absent in 100 mL';
	const u = unit ? ` ${unit}` : '';
	if (vmin != null && vmp != null) return `between ${dec(vmin)} and ${dec(vmp)}${u}`;
	if (vmin != null) return `at least ${dec(vmin)}${u}`;
	return vmp != null ? `${dec(vmp)}${u} or less` : '';
}

/** A result as reported: numbers get their decimal point and unit; censored results are words. */
export function result(rq: string | undefined, unit: string | undefined, monthly?: boolean): string {
	if (rq == null || rq === '') return '–';
	const s = rq.trim();
	if (monthly) {
		const m = s.match(/^(\d+) of (\d+)$/);
		return m ? `${num(+m[1])} of ${num(+m[2])} samples failed` : s;
	}
	if (s === 'MENOR_LD') return 'not detected';
	if (s === 'MENOR_LQ') return 'detected, below the quantification limit';
	if (/^PRESEN/i.test(s)) return 'present';
	if (/^AUSEN/i.test(s)) return 'absent';
	const v = s.replace(/(\d),(\d)/g, '$1.$2');
	return /^[<>]?\s*[\d.]+$/.test(v) && unit ? `${v} ${unit}` : v;
}

export const date = (d: string | null | undefined): string =>
	d ? new Date(d + 'T00:00:00').toLocaleDateString('en-GB', { year: 'numeric', month: 'short', day: 'numeric' }) : '';

export const monthOf = (d: string | null | undefined): string =>
	d ? new Date(d + 'T00:00:00').toLocaleDateString('en-GB', { year: 'numeric', month: 'long' }) : '';

/** "on 3 Mar 2026", or "in March 2026" for a monthly count. */
export const when = (d: string | undefined, monthly?: boolean): string => (monthly ? `in ${monthOf(d)}` : `on ${date(d)}`);

export const SRC: Record<'controle' | 'vigilancia', string> = {
	controle: 'operator’s monitoring',
	vigilancia: 'health surveillance sample'
};

export const POINT: Record<BrPoint, string> = {
	plant: 'treatment outlet',
	network: 'distribution network',
	building: 'inside a building'
};

const list = (xs: string[] | undefined, max = 4): string => {
	const u = [...new Set((xs ?? []).map(pnameEn))];
	return u.slice(0, max).join(', ') + (u.length > max ? ` and ${u.length - max} more` : '');
};

export const TIPO: Record<'SAA' | 'SAC', { label: string; pt: string }> = {
	SAA: { label: 'Water system', pt: 'Sistema de Abastecimento de Água (SAA)' },
	SAC: { label: 'Collective alternative supply', pt: 'Solução Alternativa Coletiva (SAC)' }
};

/** The bottom line for a water system. */
export function brVerdict(s: BrSystem, sinceYear: string): Verdict {
	const level: Tone = s.status;
	const reasons: string[] = [];
	const gaps: string[] = [];
	const dbp = new Map((s.dbp ?? []).map((d) => [d.name, d]));

	const open = s.open ?? [];
	for (const o of open.slice(0, 4)) {
		const d = dbp.get(o.name);
		if (d) {
			reasons.push(`${pnameEn(o.name)}: the average of the last 12 months’ results, ${dec(d.avg12)} ${o.unit ?? ''}, is above the legal limit (${limit(d.vmp, o.unit)}). Brazilian rules judge disinfection by-products on this average.`);
		} else if (o.monthly) {
			reasons.push(`${pnameEn(o.name)}: in the operator’s latest monthly report (${monthOf(o.date)}), ${result(o.rq, o.unit, true)} the legal limit (${limit(o.vmp, o.unit, o.name)}). No passing test since.`);
		} else {
			reasons.push(`${pnameEn(o.name)}: the latest result, ${result(o.rq, o.unit)} on ${date(o.date)}, is over the legal limit (${limit(o.vmp, o.unit, o.name)}). No passing test since.`);
		}
		if (o.odd) reasons.push(`The ${pnameEn(o.name).toLowerCase()} result is more than 100 times the limit, which usually means a unit was entered wrongly in the source, so it is counted as “worth knowing”, not “needs attention”. Ask the operator.`);
	}
	if (open.length > 4) reasons.push(`Also failing on the latest test: ${list(open.slice(4).map((o) => o.name), 6)}.`);
	if (s.n_over_lim && (s.past_names?.length ?? 0) > 0) {
		reasons.push(`Over a health-based limit earlier in the period (${list(s.past_names)}); later tests of the same parameter passed or, for disinfection by-products, the 12-month average stayed within the limit.`);
	}
	if (s.n_building) reasons.push(`A health-based limit was failed in ${s.n_building} ${plural(s.n_building, 'sample')} taken inside a building (${list(s.building_names)}). That can come from the building’s own pipes or water tank rather than the system.`);
	if (s.n_coli_plant) reasons.push(`Total coliform bacteria were found in treated water at the treatment outlet ${s.n_coli_plant} ${plural(s.n_coli_plant, 'time')} in the last 12 months. They must be absent there; they signal that treatment may not be working as it should, and are not themselves a health limit.`);
	if (level === 'ok') reasons.push(`Tested since ${sinceYear}; every health-based test met its limit.`);
	if (level === 'unknown') reasons.push(`No health-based test since ${sinceYear} is in the published data (no E. coli, fluoride or chemical result).`);

	const tested = new Set((s.cards ?? []).map((c) => c.grp));
	if (!tested.has('bacteria')) gaps.push(`no E. coli result since ${sinceYear}`);
	if (!tested.has('lead')) gaps.push(`no lead result since ${sinceYear}`);
	if (!tested.has('pesticides')) gaps.push(`no pesticide result since ${sinceYear}`);
	gaps.push('PFAS are not part of Brazil’s drinking-water standard and are not tested');

	const summary =
		level === 'act'
			? 'The most recent test of at least one health-based parameter failed its legal limit. This is a test result, not a legal violation: the municipal health department decides what follows, so check its notices and the operator’s.'
			: level === 'watch'
				? 'Tests found something in the last two years. Later tests passed, the sample came from inside a building, or it was a warning sign rather than a health limit. It is not necessarily a problem today; the details are below.'
				: level === 'ok'
					? 'Nothing in the published test results points to a problem. That reflects what was tested, not a guarantee about your own tap.'
					: 'There are no recent health-based test results for this system. That is not the same as clean water.';
	return { level, title: BR_TITLE[s.status], summary, reasons, gaps };
}

/** One sentence per card. */
export function cardLine(c: BrCard, sinceYear: string): string {
	if (c.state === 'act') {
		if (c.grp === 'byproducts' && c.avg12 != null) return 'The 12-month average is over the limit.';
		return c.monthly ? 'The latest monthly report had failures and nothing has passed since.' : 'The latest result is over the limit and nothing has passed since.';
	}
	if (c.state === 'watch') {
		if (c.building_only) return `Over the limit only in samples from inside a building since ${sinceYear}${c.last_over ? `, last ${date(c.last_over)}` : ''}.`;
		return `Failed ${num(c.n_over ?? 0)} ${plural(c.n_over ?? 0, 'time')} since ${sinceYear}${c.last_over ? `, last ${date(c.last_over)}` : ''}; later tests passed${c.grp === 'byproducts' ? ' or the 12-month average stayed within the limit' : ''}.`;
	}
	return `${num(c.n)} ${plural(c.n, 'sample')} tested since ${sinceYear}; all met the limit.`;
}

export const VIGIAGUA = 'https://www.gov.br/saude/pt-br/composicao/svsa/saude-ambiental/vigiagua';
export const SISAGUA = 'https://www.gov.br/saude/pt-br/composicao/svsa/saude-ambiental/vigiagua/sisagua';
export const DECRETO_5440 = 'https://www.planalto.gov.br/ccivil_03/_ato2004-2006/2005/decreto/d5440.htm';

/** System and operator names are upper case in the files. */
export const sysName = (s: string): string =>
	s.toLowerCase().replace(/(^|[\s\-/('’.])(\p{L})/gu, (_m, a: string, b: string) => a + b.toUpperCase())
		.replace(/\b(Saa|Sac|Eta|Uta|Ete|Sia|Ssd|Cagece|Sabesp|Embasa|Casan|Corsan|Copasa|Sanepar|Saneago|Compesa|Caesb|Cedae|Casal|Deso|Cosanpa|Caern|Cagepa|Agespisa|Caema|Caerd|Saae)\b/g, (m) => m.toUpperCase());
