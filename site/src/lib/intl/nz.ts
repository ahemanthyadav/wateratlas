// New Zealand: types and wording for the /nz pages. The status level comes from the
// pipeline (pipeline/sql/intl/nz/03_supply_summary.sql); this file only words it.
import { num, plural } from '$lib/format';
import type { Tone, Verdict } from '$lib/status';

export type NzStatus = 'act' | 'watch' | 'ok' | 'unknown';
/** Register flags: whether a required barrier is in place in every plant/zone. */
export type NzFlag = 'yes' | 'no' | 'na' | 'undetermined';
/** DWQAR rules verdicts, as the pipeline reduces them. Missing = not applicable. */
export type NzRule = 'met' | 'almost' | 'partly' | 'none' | 'no_report' | 'invalid';
export type NzRuleKey =
	| 'source' | 'cyano' | 'bacteria' | 'protozoa' | 'small' | 'treat_chem' | 'dz_chem' | 'dz_micro' | 'dz_safety' | 'residual';

export interface NzSource {
	name: string; publisher: string; url: string; licence: string; licence_url: string;
	attribution: string; retrieved: string;
}

export interface NzRegionRow {
	code: string; name: string; slug: string; supplies: number;
	act?: number; watch?: number; ok?: number; unknown?: number; pop?: number;
}

export interface NzMeta {
	country: 'nz'; name: string; built: string; data_through: string; year: number; published: string;
	unit: string; units: string; status_rule: string; report_url: string; report_page: string;
	sources: NzSource[];
	counts: {
		supplies: number; suppliers: number; people: number; in_rules: number; private: number; no_pop: number;
		status_act: number; status_watch: number; status_ok: number; status_unknown: number;
		people_act: number; people_watch: number; people_ok: number; people_unknown: number;
		lt_advisory_end: number; barrier_missing: number; germ_rules_failed: number;
		with_ecoli: number; with_chem: number; with_temporary: number; lab_ecoli: number; lab_chem: number;
	};
	regions: NzRegionRow[];
	by_category: { category: string; supplies: number; people?: number; act: number; watch: number; ok: number; unknown: number }[];
}

/** One supply page. Missing keys mean null / false / 0 (the exporter drops them). */
export interface NzSupply {
	id: string; name: string; supply_type?: string; supplier?: string; category?: string;
	council?: boolean; private?: boolean; pop?: number;
	region: string; region_name: string; region_slug: string;
	pathway?: string;
	protozoa_barrier?: NzFlag; bacteria_barrier?: NzFlag; residual_barrier?: NzFlag;
	dwsp?: 'lodged' | 'lodged_voluntary' | 'missing' | 'not_required';
	n_sup_unsafe?: number; n_sup_mav?: number; n_lab_ecoli?: number; n_lab_chem?: number;
	n_aluminium?: number; n_arsenic?: number; n_lead?: number; n_manganese?: number; n_chlorine?: number;
	n_nitrate?: number; n_dbp?: number; n_other_chem?: number;
	tmp_n?: number; tmp_boil?: number; tmp_dnd?: number; tmp_dnu?: number; tmp_info?: number;
	lt_n?: number; lt_boil?: number; lt_dnd?: number; lt_dnu?: number; lt_info?: number; lt_end?: number;
	advisory_days?: number;
	in_rules?: boolean;
	r_source?: NzRule; r_cyano?: NzRule; r_bacteria?: NzRule; r_protozoa?: NzRule; r_small?: NzRule;
	r_treat_chem?: NzRule; r_dz_chem?: NzRule; r_dz_micro?: NzRule; r_dz_safety?: NzRule; r_residual?: NzRule;
	cyano_low?: number; cyano_medium?: number; cyano_high?: number; cyano_none?: number; sources_continuous?: number;
	src_ecoli_nd?: number; src_ecoli_1_10?: number; src_ecoli_11_100?: number; src_ecoli_100?: number; src_ecoli_n?: number;
	src_as_nd?: number; src_as_lt10?: number; src_as_10_50?: number; src_as_50_100?: number; src_as_over?: number; src_as_n?: number;
	src_no3_nd?: number; src_no3_lt10?: number; src_no3_10_50?: number; src_no3_50_100?: number; src_no3_over?: number; src_no3_n?: number;
	status: NzStatus;
	act_why?: ('advisory' | 'barrier' | 'rules')[];
	watch_why?: ('advisory' | 'ecoli' | 'chem' | 'supplier' | 'rules' | 'unreported' | 'residual' | 'plan')[];
	germ_failed?: NzRuleKey[]; rules_short?: NzRuleKey[]; rules_unreported?: NzRuleKey[];
}

export interface NzRegion {
	code: string; name: string; slug: string; supplies: number;
	act?: number; watch?: number; ok?: number; unknown?: number; pop?: number; pop_act?: number; worst: NzStatus;
	list?: { id: string; name: string; supplier?: string; supply_type?: string; pop?: number; status: NzStatus }[];
}

export interface NzSearchItem { id: string; name: string; kind: 'supply' | 'region'; sub?: string }

export const NZ_TITLE: Record<NzStatus, string> = {
	act: 'Needs attention',
	watch: 'Worth knowing',
	ok: 'No concerns on record',
	unknown: 'No compliance reports'
};

export const NZ_SHORT: Record<NzStatus, string> = {
	act: 'Needs attention',
	watch: 'Worth knowing',
	ok: 'No concerns',
	unknown: 'No reports'
};

/** DWQAR rule categories, in the regulator's words. */
export const RULES: Record<NzRuleKey, { label: string; germ?: boolean }> = {
	source: { label: 'Source water monitoring' },
	cyano: { label: 'Cyanobacteria risk assessment' },
	bacteria: { label: 'Bacterial treatment', germ: true },
	protozoa: { label: 'Protozoa treatment', germ: true },
	small: { label: 'Treatment for small and medium supplies', germ: true },
	treat_chem: { label: 'Treatment chemical monitoring' },
	dz_chem: { label: 'Distribution zone chemical monitoring' },
	dz_micro: { label: 'Distribution zone microbiological monitoring' },
	dz_safety: { label: 'Distribution system safety assurance' },
	residual: { label: 'Residual disinfection' }
};
export const RULE_ORDER = Object.keys(RULES) as NzRuleKey[];

export const RULE_WORDS: Record<NzRule, string> = {
	met: 'All met',
	almost: 'Almost met (95–99%)',
	partly: 'Partially met (1–94%)',
	none: 'None met (0%)',
	no_report: 'No reports submitted',
	invalid: 'Invalid reports'
};

export const RULE_TONE: Record<NzRule, Tone> = {
	met: 'ok', almost: 'watch', partly: 'watch', none: 'watch', no_report: 'unknown', invalid: 'unknown'
};

export const rule = (s: NzSupply, k: NzRuleKey): NzRule | undefined => s[`r_${k}`];

const lower = (k: NzRuleKey) => RULES[k].label.toLowerCase();
const listRules = (ks: NzRuleKey[] | undefined): string => {
	const xs = (ks ?? []).map(lower);
	return xs.length <= 1 ? (xs[0] ?? '') : `${xs.slice(0, -1).join(', ')} and ${xs[xs.length - 1]}`;
};

const ADVICE_URL = 'https://www.taumataarowai.govt.nz/for-the-public/drinking-water-in-an-emergency/drinking-water-notices';
export const LINKS = {
	notices: ADVICE_URL,
	boil: 'https://www.taumataarowai.govt.nz/for-the-public/drinking-water-in-an-emergency/stay-safe-during-a-boil-water-notice',
	concerned: 'https://www.taumataarowai.govt.nz/for-the-public/are-you-concerned-about-your-drinking-water',
	register: 'https://hinekorako.taumataarowai.govt.nz/publicregister/supplies',
	registers: 'https://www.taumataarowai.govt.nz/for-the-public/public-registers',
	public: 'https://www.taumataarowai.govt.nz/for-the-public'
};

/** "a long-term boil-water notice" etc., from the category counts. */
function ltKinds(s: NzSupply): string {
	const k = [s.lt_boil ? 'boil-water' : '', s.lt_dnd ? 'do-not-drink' : '', s.lt_dnu ? 'do-not-use' : ''].filter(Boolean);
	return k.join(' / ') || 'boil-water, do-not-drink or do-not-use';
}

function tmpKinds(s: NzSupply): string {
	const k = [
		s.tmp_boil ? `${s.tmp_boil} boil-water` : '', s.tmp_dnd ? `${s.tmp_dnd} do-not-drink` : '',
		s.tmp_dnu ? `${s.tmp_dnu} do-not-use` : '', s.tmp_info ? `${s.tmp_info} informational` : ''
	].filter(Boolean);
	return k.join(', ');
}

/** Chemicals named in the laboratory notifications, with counts. */
export function chemList(s: NzSupply): string {
	const xs: [string, number | undefined][] = [
		['nitrate', s.n_nitrate], ['arsenic', s.n_arsenic], ['lead', s.n_lead], ['manganese', s.n_manganese],
		['aluminium', s.n_aluminium], ['chlorine', s.n_chlorine], ['disinfection by-products', s.n_dbp],
		['other chemicals', s.n_other_chem]
	];
	return xs.filter(([, n]) => n).map(([name, n]) => `${name} (${n})`).join(', ');
}

/** The bottom line for a supply. */
export function nzVerdict(s: NzSupply, year: number): Verdict {
	const level: Tone = s.status;
	const reasons: string[] = [];
	const gaps: string[] = [];
	const act = s.act_why ?? [];
	const watch = s.watch_why ?? [];

	if (act.includes('advisory'))
		reasons.push(`A long-term ${ltKinds(s)} notice was still in force at the end of ${year}. Check with ${s.supplier ?? 'the supplier'} whether it still applies today.`);
	if (act.includes('barrier')) {
		const which = [s.bacteria_barrier === 'no' ? 'bacteria' : '', s.protozoa_barrier === 'no' ? 'protozoa (such as Giardia and Cryptosporidium)' : '']
			.filter(Boolean).join(' and ');
		reasons.push(`The regulator’s register says at least one treatment plant is missing a required treatment barrier against ${which}.`);
	}
	if (act.includes('rules'))
		reasons.push(`The supplier’s own reports for ${year} met under 95% of the requirements for ${listRules(s.germ_failed)}.`);

	if (watch.includes('advisory')) {
		const t = tmpKinds(s);
		if (s.tmp_n) reasons.push(`${s.tmp_n} temporary ${plural(s.tmp_n, 'notice')} to consumers during ${year}${t ? ` (${t})` : ''}.`);
		if ((s.lt_n ?? 0) > (s.lt_end ?? 0)) reasons.push(`A long-term notice was in force during ${year} and lifted before the end of the year.`);
		if (s.lt_info) reasons.push(`A long-term informational notice to consumers during ${year}.`);
	}
	if (watch.includes('ecoli'))
		reasons.push(`A laboratory notified the regulator ${s.n_lab_ecoli} ${plural(s.n_lab_ecoli ?? 0, 'time')} in ${year} that E. coli was found in the drinking water.`);
	if (watch.includes('chem'))
		reasons.push(`A laboratory notified ${s.n_lab_chem} ${plural(s.n_lab_chem ?? 0, 'result')} above a maximum acceptable value in ${year}: ${chemList(s)}.`);
	if (watch.includes('supplier')) {
		const parts = [
			s.n_sup_unsafe ? `${s.n_sup_unsafe} ${plural(s.n_sup_unsafe, 'notification')} that the water was or may have been unsafe` : '',
			s.n_sup_mav ? `${s.n_sup_mav} ${plural(s.n_sup_mav, 'notification')} of a result above a maximum acceptable value` : ''
		].filter(Boolean);
		reasons.push(`The supplier sent the regulator ${parts.join(', and ')}.`);
	}
	if (watch.includes('rules')) {
		const other = (s.rules_short ?? []).filter((k) => !(s.germ_failed ?? []).includes(k));
		if (other.length) reasons.push(`Rules not fully met in ${year}: ${listRules(other)}.`);
	}
	if (watch.includes('unreported'))
		reasons.push(`No valid report in ${year} for ${listRules(s.rules_unreported)}.`);
	if (watch.includes('residual'))
		reasons.push('The register says residual disinfection (such as chlorine kept in the pipes) is missing from a distribution zone where it is required.');
	if (watch.includes('plan')) reasons.push('A drinking water safety plan is required but had not been lodged by 31 December.');

	if (level === 'ok') reasons.push(`The supplier reported against the rules for ${year} and met every one that applies; no notices and no notifications.`);
	if (level === 'unknown')
		reasons.push(
			s.private
				? 'The regulator publishes rules reports for council and government supplies only. Nothing else in the record for this private or community supply was flagged.'
				: `No valid rules report for ${year}. Nothing else in the record was flagged.`
		);

	gaps.push('test results (the regulator does not publish them per supply)');
	if (!s.in_rules) gaps.push('performance against the rules (not published for private and community supplies)');
	if (s.bacteria_barrier === 'undetermined' || s.protozoa_barrier === 'undetermined') gaps.push('whether all treatment barriers are in place (not determined on the register)');

	const summary =
		level === 'act'
			? `The regulator’s records for ${year} show a problem with protection against germs or a long-term notice still in force at year end. This is a compliance record, not a test result: ask ${s.supplier ?? 'the supplier'} about the current situation and follow any notice in force.`
			: level === 'watch'
				? `Something in the regulator’s records for ${year} is worth knowing. It may have been dealt with already and does not on its own mean the water was unsafe; the details are below.`
				: level === 'ok'
					? `Nothing in the regulator’s records for ${year} points to a problem. That reflects what the supplier reported, not a guarantee about your own tap.`
					: `There is no compliance report for this supply in ${year}. That is not the same as no problems.`;
	return { level, title: NZ_TITLE[s.status], summary, reasons, gaps };
}

export const flagText: Record<NzFlag, string> = {
	yes: 'in place',
	no: 'missing where required',
	na: 'not required',
	undetermined: 'not determined'
};

export const pathwayText = (p: string | undefined): string =>
	p === 'DWSP' ? 'Drinking water safety plan' : p === 'Acceptable Solution' ? 'Acceptable solution' : (p ?? '–');

export const people = (n: number | undefined): string => (n ? `${num(n)} ${plural(n, 'person', 'people')}` : 'population not reported');

/** One card in "What's in the water". There are no test values in the source: each
 *  card counts the regulator's records for one group in the year, with the limit. */
export interface NzCardData {
	key: string;
	label: string;
	tone: Tone;
	/** The headline: a count of notifications, or the state of a treatment barrier. */
	value: string;
	limit?: string;
	line: string;
	notes: string[];
}

const srcLine = (what: string, over: number | undefined, n: number | undefined, mid?: number): string | null =>
	n ? `Source water before treatment: ${num(n)} ${plural(n, 'sample')} tested for ${what}` +
		(over ? `, ${num(over)} above the drinking-water limit` : ', none above the drinking-water limit') +
		(mid ? ` (${num(mid)} between half the limit and the limit)` : '') +
		'. Source water is not what reaches the tap; exceedances there are not notifiable.' : null;

function chemCard(s: NzSupply, year: number, key: string, label: string, n: number | undefined, limit: string,
	notes: (string | null)[] = []): NzCardData {
	const tested = s.r_dz_chem === 'met';
	return {
		key, label, limit,
		tone: n ? 'watch' : tested ? 'ok' : 'unknown',
		value: n ? `${n} ${plural(n, 'notification')} in ${year}` : `None notified in ${year}`,
		line: n
			? `A laboratory notified the regulator of ${n} ${plural(n, 'result')} above the limit in ${year}.`
			: tested
				? `No laboratory notified a result above the limit, and the supplier met its chemical monitoring rules.`
				: `No laboratory notified a result above the limit. How often it was tested is not in the record, so this is not the same as “below the limit”.`,
		notes: notes.filter((x): x is string => !!x)
	};
}

export function nzCards(s: NzSupply, year: number): NzCardData[] {
	const cards: NzCardData[] = [];
	const ltProtective = (s.act_why ?? []).includes('advisory');
	const tmp = s.tmp_n ?? 0;
	cards.push({
		key: 'notices', label: 'Boil-water and other notices',
		tone: ltProtective ? 'act' : tmp || s.lt_n ? 'watch' : 'ok',
		value: ltProtective ? `Long-term ${ltKinds(s)} notice in force on 31 Dec ${year}`
			: tmp || s.lt_n ? `${tmp + (s.lt_n ?? 0)} ${plural(tmp + (s.lt_n ?? 0), 'notice')} in ${year}` : `None in ${year}`,
		line: tmp || s.lt_n
			? [tmp ? `${tmp} temporary (${tmpKinds(s)})` : '', s.lt_n ? `${s.lt_n} long-term, ${s.lt_end ?? 0} still in force at year end` : '']
				.filter(Boolean).join('; ') + (s.advisory_days ? `. A notice was in force on ${s.advisory_days} ${plural(s.advisory_days, 'day')} of the year.` : '.')
			: `No notice to consumers was recorded for ${year}.`,
		notes: []
	});

	const ecoli = s.n_lab_ecoli ?? 0;
	const bactGerm = s.bacteria_barrier === 'no' || (s.germ_failed ?? []).some((k) => k === 'bacteria' || k === 'small');
	cards.push({
		key: 'ecoli', label: 'E. coli and bacterial treatment',
		limit: 'E. coli: none in 100 mL (laboratories notify any detection of 1 or more per 100 mL)',
		tone: bactGerm ? 'act' : ecoli || s.r_bacteria === 'almost' || s.r_dz_micro === 'almost' || s.r_dz_micro === 'partly' || s.r_dz_micro === 'none' ? 'watch'
			: s.r_dz_micro === 'met' ? 'ok' : 'unknown',
		value: ecoli ? `${ecoli} ${plural(ecoli, 'notification')} in ${year}` : `None notified in ${year}`,
		line: (ecoli ? `A laboratory found E. coli in the drinking water and notified the regulator ${ecoli} ${plural(ecoli, 'time')}.`
			: s.r_dz_micro === 'met' ? 'No E. coli notified, and the supplier met its microbiological monitoring rules.'
				: 'No E. coli notified. How often it was tested is not in the record.') +
			` Bacterial treatment barrier: ${flagText[s.bacteria_barrier ?? 'undetermined']}.`,
		notes: [
			s.r_bacteria ? `Bacterial treatment rules: ${RULE_WORDS[s.r_bacteria]}.` : '',
			s.r_small ? `Treatment rules for small and medium supplies: ${RULE_WORDS[s.r_small]}.` : '',
			s.src_ecoli_n ? `Source water before treatment: E. coli found in ${num((s.src_ecoli_1_10 ?? 0) + (s.src_ecoli_11_100 ?? 0) + (s.src_ecoli_100 ?? 0))} of ${num(s.src_ecoli_n)} ${plural(s.src_ecoli_n, 'sample')}. Source water is not what reaches the tap.` : ''
		].filter(Boolean)
	});

	const protoGerm = s.protozoa_barrier === 'no' || (s.germ_failed ?? []).includes('protozoa');
	cards.push({
		key: 'protozoa', label: 'Protozoa (Giardia, Cryptosporidium)',
		limit: 'No test limit is reported: protection rests on a treatment barrier',
		tone: protoGerm ? 'act' : s.r_protozoa === 'almost' ? 'watch'
			: s.protozoa_barrier === 'yes' || s.protozoa_barrier === 'na' ? 'ok' : 'unknown',
		value: `Barrier ${flagText[s.protozoa_barrier ?? 'undetermined']}`,
		line: s.protozoa_barrier === 'no' ? 'The register says at least one treatment plant lacks a required protozoa barrier.'
			: s.protozoa_barrier === 'yes' ? 'The register says every treatment plant that needs a protozoa barrier has one.'
				: s.protozoa_barrier === 'na' ? 'The register says no protozoa barrier is required for this supply.'
					: 'The register does not say whether a protozoa barrier is in place.',
		notes: s.r_protozoa ? [`Protozoa treatment rules: ${RULE_WORDS[s.r_protozoa]}.`] : []
	});

	cards.push(chemCard(s, year, 'nitrate', 'Nitrate', s.n_nitrate, '50 mg/L as nitrate (short-term maximum acceptable value)',
		[srcLine('nitrate', s.src_no3_over, s.src_no3_n, s.src_no3_50_100)]));
	cards.push(chemCard(s, year, 'arsenic', 'Arsenic', s.n_arsenic, '0.01 mg/L (maximum acceptable value)',
		[srcLine('arsenic', s.src_as_over, s.src_as_n, s.src_as_50_100)]));
	cards.push(chemCard(s, year, 'lead', 'Lead', s.n_lead, '0.01 mg/L (maximum acceptable value)'));
	cards.push(chemCard(s, year, 'manganese', 'Manganese', s.n_manganese, '0.4 mg/L (maximum acceptable value)'));
	const other = (s.n_aluminium ?? 0) + (s.n_chlorine ?? 0) + (s.n_dbp ?? 0) + (s.n_other_chem ?? 0);
	const otherNames = [
		s.n_aluminium ? `aluminium ${s.n_aluminium}` : '', s.n_chlorine ? `chlorine ${s.n_chlorine}` : '',
		s.n_dbp ? `disinfection by-products ${s.n_dbp}` : '', s.n_other_chem ? `others ${s.n_other_chem}` : ''
	].filter(Boolean);
	cards.push(chemCard(s, year, 'other', 'Other chemicals', other,
		'Aluminium 1.0 mg/L, chlorine 5.0 mg/L, copper 2.0 mg/L, fluoride 1.5 mg/L; disinfection by-products vary',
		[otherNames.length ? `Notified: ${otherNames.join(', ')}.` : null]));

	const resid = s.r_residual;
	cards.push({
		key: 'residual', label: 'Residual disinfection',
		limit: 'Disinfectant (such as chlorine) kept in the pipes where the rules require it',
		tone: s.residual_barrier === 'no' || (resid && resid !== 'met' && resid !== 'no_report' && resid !== 'invalid') ? 'watch'
			: s.residual_barrier === 'yes' || s.residual_barrier === 'na' ? 'ok' : 'unknown',
		value: s.residual_barrier === 'na' ? 'Not required' : `${flagText[s.residual_barrier ?? 'undetermined'].replace(/^./, (c) => c.toUpperCase())}`,
		line: s.residual_barrier === 'no' ? 'The register says it is missing from a distribution zone where it is required.'
			: s.residual_barrier === 'yes' ? 'The register says it is in place in every zone that requires it.'
				: s.residual_barrier === 'na' ? 'The register says it is not required for this supply.' : 'Not determined on the register.',
		notes: resid ? [`Residual disinfection rules: ${RULE_WORDS[resid]}.`] : []
	});
	return cards;
}
