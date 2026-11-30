// Estonia: types and wording for the /ee pages. The status level comes from the
// pipeline (pipeline/sql/intl/ee/03_system_summary.sql); this file only words it.
import { plural } from '$lib/format';
import type { Tone, Verdict } from '$lib/status';

export type EeStatus = 'act' | 'watch' | 'ok' | 'unknown';
export type EeGroup = 'lead' | 'pfas' | 'nitrate' | 'arsenic' | 'fluoride' | 'bacteria' | 'pesticides' | 'byproducts' | 'other' | 'radio';

export interface EeSource {
	name: string; publisher: string; url: string; licence: string; licence_url: string;
	attribution: string; retrieved: string; portal?: string;
}

export interface EeMeta {
	country: 'ee'; name: string; built: string; data_through: string; window_start: string;
	unit: string; units: string; status_rule: string; sources: EeSource[];
	data_licence: { licence: string; licence_url: string; share_alike: boolean; note: string };
	counts: {
		systems: number; systems_older?: number; consumers: number; samples: number; results: number;
		results_failed?: number; samples_other_water?: number; map_points?: number; map_register?: number;
		map_points_sampling?: number; map_settlement?: number; rated_noncompliant?: number;
		status_act?: number; status_watch?: number; status_ok?: number; status_unknown?: number;
		people_act?: number; people_watch?: number; people_ok?: number; people_unknown?: number;
	};
	purposes: { purpose: string; n: number }[];
	counties: { name: string; systems: number; people?: number; act?: number; watch?: number; ok?: number; unknown?: number }[];
	/** Parameters behind the most "act" systems: name, number of systems. */
	act_drivers: { name: string; systems: number }[];
}

/** One parameter group on a system page. Missing keys mean null/false/0. */
export interface EeCard {
	grp: EeGroup;
	state: 'act' | 'watch' | 'ok';
	/** Samplings in the window in which the group was tested. */
	n: number;
	n_params?: number;
	/** Latest result of the headline parameter (none for groups without one). */
	name?: string; value?: number; rq?: string; unit?: string; lim?: string; date?: string; fail?: boolean; point?: string;
	n_over?: number; last_over?: string; over_names?: string[];
}

export interface EeFailed {
	date: string; name: string; rq?: string; unit?: string; kind: 'health' | 'indicator' | 'radio' | 'other';
	grp?: EeGroup; lim?: string; open?: boolean; purpose?: string; point?: string;
}

export interface EeSystem {
	id: string; name: string; in_register?: boolean;
	operator?: string; consumers?: number; m3_day?: number;
	county?: string; municipality?: string; places?: string[]; areas?: string[];
	types?: string; last_inspection?: string; rating?: 'vastav' | 'mittevastav'; rating_date?: string; notes?: string;
	n_points?: number; control_plan?: boolean; control_plan_until?: string;
	n_samples?: number; first_sample?: string; last_sample?: string; n_points_sampled?: number; n_results?: number;
	n_open?: number; n_past?: number; past_names?: string[];
	n_micro_recent?: number; micro_names?: string[]; last_micro?: string;
	n_radio?: number; radio_names?: string[];
	n_flag_only?: number; last_flag_only?: string;
	n_ind?: number; n_ind_recent?: number; ind_names?: string[]; last_ind?: string;
	status: EeStatus;
	loc_kind?: 'register' | 'sampling_points' | 'settlement' | 'municipality';
	loc?: [number, number];
	cards?: EeCard[];
	open?: { name: string; rq?: string; unit?: string; lim?: string; date: string; grp?: EeGroup; point?: string }[];
	failed?: EeFailed[];
	purposes?: { purpose: string; n: number }[];
}

export interface EeSearchItem { id: string; name: string; kind: 'system'; sub?: string; k?: string }

export const EE_TITLE: Record<EeStatus, string> = {
	act: 'Needs attention',
	watch: 'Worth knowing',
	ok: 'No concerns on record',
	unknown: 'No recent tests'
};

/** Card titles, in English with the Estonian term the Health Board uses. */
export const GROUPS: Record<EeGroup, { label: string; et: string }> = {
	lead: { label: 'Lead', et: 'Plii' },
	pfas: { label: 'PFAS', et: 'PFASide summa' },
	nitrate: { label: 'Nitrate and nitrite', et: 'Nitraat, nitrit' },
	arsenic: { label: 'Arsenic', et: 'Arseen' },
	fluoride: { label: 'Fluoride', et: 'Fluoriid' },
	bacteria: { label: 'E. coli and enterococci', et: 'Escherichia coli, soole enterokokid' },
	pesticides: { label: 'Pesticides', et: 'Pestitsiidid' },
	byproducts: { label: 'Disinfection by-products', et: 'Trihalometaanid, bromaat, kloraat' },
	other: { label: 'Other health-based limits', et: 'Muud keemilised kvaliteedinäitajad' },
	radio: { label: 'Radioactivity', et: 'Radioloogilised näitajad' }
};

export const GROUP_ORDER: EeGroup[] = ['lead', 'pfas', 'nitrate', 'arsenic', 'fluoride', 'bacteria', 'pesticides', 'byproducts', 'other', 'radio'];

// English names for the parameters seen most often; others keep their Estonian name.
const EN: Record<string, string> = {
	Plii: 'Lead',
	'PFASide summa': 'Sum of 20 PFAS',
	'PFASid kokku': 'PFAS total',
	Nitraat: 'Nitrate',
	Nitraadid: 'Nitrate',
	Nitrit: 'Nitrite',
	Nitritid: 'Nitrite',
	Arseen: 'Arsenic',
	Fluoriid: 'Fluoride',
	Fluoriidid: 'Fluoride',
	'Escherichia coli': 'E. coli',
	'Escherichia coli (Colilert)': 'E. coli',
	Enterokokid: 'Enterococci',
	'Soole enterokokid': 'Intestinal enterococci',
	'Fekaalsed streptokokid': 'Faecal streptococci',
	'Coli-laadsed bakterid': 'Coliform bacteria',
	'Coli-laadsed bakterid (Colilert)': 'Coliform bacteria',
	'Clostridium perfringens (koos eostega)': 'Clostridium perfringens',
	'Kolooniate arv 22 °C': 'Colony count at 22 °C',
	'Pestitsiidide summa': 'Total pesticides',
	Pestitsiidid: 'Pesticides',
	'Kloridasoon-desfenüül': 'Chloridazon-desphenyl',
	Kloridasoon: 'Chloridazon',
	Glüfosaat: 'Glyphosate',
	AMPA: 'AMPA (glyphosate metabolite)',
	'Trihalometaanide summa': 'Trihalomethanes (sum)',
	Bromaat: 'Bromate',
	Kloraat: 'Chlorate',
	Klorit: 'Chlorite',
	Boor: 'Boron',
	Antimon: 'Antimony',
	Benseen: 'Benzene',
	'Benso(a)püreen': 'Benzo(a)pyrene',
	'Bisfenool A': 'Bisphenol A',
	Elavhõbe: 'Mercury',
	Kaadmium: 'Cadmium',
	Kroom: 'Chromium',
	Nikkel: 'Nickel',
	Seleen: 'Selenium',
	Tsüaniid: 'Cyanide',
	Uraan: 'Uranium',
	Vask: 'Copper',
	'Mikrotsüstiin-LR': 'Microcystin-LR',
	'Tetrakloroeteen ja trikloroeteen': 'Tetrachloroethene + trichloroethene',
	'PAH-d summa': 'PAHs (sum)',
	Indikatiivdoos: 'Indicative dose',
	Efektiivdoos: 'Effective dose',
	Raud: 'Iron',
	Üldraud: 'Iron (total)',
	Mangaan: 'Manganese',
	Ammoonium: 'Ammonium',
	Kloriid: 'Chloride',
	Naatrium: 'Sodium',
	Sulfaat: 'Sulphate',
	Alumiinium: 'Aluminium',
	Oksüdeeritavus: 'Oxidisability',
	Elektrijuhtivus: 'Conductivity',
	'Hägusus (NTU)': 'Turbidity',
	Hägusus: 'Turbidity',
	pH: 'pH',
	'Jääkkloor (vaba)': 'Free residual chlorine',
	'Jääkkloor (üld)': 'Total residual chlorine',
	Lõhn: 'Odour',
	'Lõhn (lahjendusaste)': 'Odour',
	Maitse: 'Taste',
	'Maitse (lahjendusaste)': 'Taste',
	'Värvus (Pt-Co skaala)': 'Colour'
};

/** "Lead (Plii)". */
export function pname(et: string | undefined): string {
	if (!et) return '';
	const en = EN[et];
	return !en ? et : en.toLowerCase() === et.toLowerCase() ? en : `${en} (${et})`;
}

export const pnameEn = (et: string | undefined): string => (et ? (EN[et] ?? et) : '');

/** Units as written in the files, tidied for reading. */
export function unit(u: string | undefined): string {
	if (!u) return '';
	return u.replace('PMÜ', 'CFU').replace('arv/', 'count per ').replace(/\/\s*(\d+)\s*ml/, ' per $1 ml').replace('pH ühik', '').trim();
}

/** A result as the lab reported it ("<0.5", "1.8", "ei leitud"), with its unit. */
export function result(rq: string | undefined, u: string | undefined): string {
	if (rq == null || rq === '') return '–';
	const t = rq.trim().toLowerCase();
	if (t === 'ei leitud' || t === 'ei esine' || t === 'alla määramispiiri') return 'not detected';
	const un = unit(u);
	return /^[<>≤]?=?\s*[\d.,]+$/.test(rq.trim()) && un ? `${rq.trim()} ${un}` : rq;
}

export const date = (d: string | null | undefined): string =>
	d ? new Date(d + 'T00:00:00').toLocaleDateString('en-GB', { year: 'numeric', month: 'short', day: 'numeric' }) : '';

const list = (xs: string[] | undefined, max = 4): string => {
	const u = [...new Set((xs ?? []).map(pnameEn))];
	return u.slice(0, max).join(', ') + (u.length > max ? ` and ${u.length - max} more` : '');
};

/** Sampling purposes (proovivõtu eesmärk) in English. */
export function purpose(p: string | undefined): string {
	if (!p) return '';
	if (p.startsWith('Sihtuuring')) return `Targeted survey (${p})`;
	const M: Record<string, string> = {
		Enesekontroll: 'Operator’s own monitoring',
		Tellimustöö: 'Commissioned analysis',
		'Muu tellimustöö': 'Other commissioned analysis',
		Seire: 'Health Board monitoring',
		'Ohu kahtlus': 'Suspected hazard',
		'Ohu ennetus': 'Hazard prevention',
		Järelkontroll: 'Follow-up check',
		Kontroll: 'Inspection',
		Järelvalve: 'Supervision',
		'Not stated': 'Not stated'
	};
	return M[p] ? `${M[p]} (${p})` : p;
}

/** The bottom line for a water system. */
export function eeVerdict(s: EeSystem, sinceYear: string): Verdict {
	const level: Tone = s.status;
	const reasons: string[] = [];
	const gaps: string[] = [];

	const open = s.open ?? [];
	for (const o of open.slice(0, 4)) {
		reasons.push(
			`${pnameEn(o.name)}: the latest result, ${result(o.rq, o.unit)} on ${date(o.date)}${o.point ? ` (${o.point})` : ''}, did not meet the requirements${o.lim ? ` (limit ${o.lim})` : ''}. No passing result since.` +
				(o.grp === 'lead' ? ' Lead at the tap usually comes from a building’s own pipes, so one sample describes one tap.' : '')
		);
	}
	if (open.length > 4) reasons.push(`Also failing on the latest test: ${list(open.slice(4).map((o) => o.name), 6)}.`);
	if (s.n_past) {
		reasons.push(`A health-based result failed ${s.n_past} ${plural(s.n_past, 'time')} since ${sinceYear} (${list(s.past_names)}); later results of the same parameter passed.`);
	}
	if (s.n_micro_recent) reasons.push(`Indicator bacteria (${list(s.micro_names)}) were found ${s.n_micro_recent} ${plural(s.n_micro_recent, 'time')} in the last 12 months. They signal that the treatment or network may let germs through; they are not themselves a health limit.`);
	if (s.n_radio) reasons.push(`A radiological screening value was exceeded (${list(s.radio_names)}). That triggers an assessment by the authorities; it is not a limit.`);
	if (s.n_flag_only) reasons.push(`The inspector marked ${s.n_flag_only} lab ${plural(s.n_flag_only, 'report')} as not meeting the requirements, but no failing result is in the published file.`);
	if (s.rating === 'mittevastav') reasons.push(`The Health Board’s latest overall rating of this system${s.rating_date ? ` (${date(s.rating_date)})` : ''} is “does not comply” (mittevastav).${s.notes ? ' The inspector’s note is below.' : ''}`);
	if (level === 'ok') reasons.push(`Tested ${s.n_samples ?? 0} times since ${sinceYear}; every health-based result met the requirements.`);
	if (level === 'unknown') reasons.push(`No published drinking-water sample since ${sinceYear}.`);

	const tested = new Set((s.cards ?? []).map((c) => c.grp));
	if (!tested.has('lead')) gaps.push(`no lead result since ${sinceYear}`);
	if (!tested.has('pfas')) gaps.push(`no PFAS result since ${sinceYear}`);
	if (!tested.has('pesticides')) gaps.push(`no pesticide result since ${sinceYear}`);

	const summary =
		level === 'act'
			? 'The most recent published test of at least one health-based parameter did not meet the requirements. This is a test result, not a legal violation: the Health Board assesses the risk and decides whether the water may still be drunk, so check its notices and the operator’s.'
			: level === 'watch'
				? 'The published record shows something in the last few years. Later tests passed, or it was a warning sign rather than a health limit. It is not necessarily a problem today; the details are below.'
				: level === 'ok'
					? 'Nothing in the published test results points to a problem. That reflects what was tested, not a guarantee about your own tap.'
					: 'There are no recent published test results for this system. That is not the same as clean water.';
	return { level, title: EE_TITLE[s.status], summary, reasons, gaps };
}

/** One sentence per card. */
export function cardLine(c: EeCard, sinceYear: string): string {
	if (c.state === 'act') return 'The latest result did not meet the requirements and nothing has passed since.';
	if (c.state === 'watch') {
		if (c.grp === 'radio') return `Over the screening value ${c.n_over} ${plural(c.n_over ?? 0, 'time')} since ${sinceYear}${c.last_over ? `, last on ${date(c.last_over)}` : ''}.`;
		return `Failed ${c.n_over} ${plural(c.n_over ?? 0, 'time')} since ${sinceYear}${c.last_over ? `, last on ${date(c.last_over)}` : ''}; later results passed.`;
	}
	return `Tested in ${c.n} ${plural(c.n, 'sampling')} since ${sinceYear}; all met the requirements.`;
}

export const HEALTH_BOARD_WATER = 'https://www.terviseamet.ee/ohutu-elu-ja-opikeskkond/vesi/joogivesi';
export const REGULATION = 'https://www.riigiteataja.ee/akt/115032023010';
/** The Health Board's own public page for a system, with every sample. */
export const systemUrl = (id: string): string => `https://vtiav.sm.ee/frontpage/show?active_tab_id=JV&id=${encodeURIComponent(id)}`;
