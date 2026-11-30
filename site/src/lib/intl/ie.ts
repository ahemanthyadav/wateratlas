// Ireland section (docs/intl/ie.md). Shapes mirror pipeline/intl/ie.py's export;
// as everywhere, a missing key means null / false.
import type { Tone, Verdict } from '$lib/status';
import { plural } from '$lib/format';

export type IeStatus = Tone;

export interface IeSource {
	name: string;
	publisher: string;
	url: string;
	licence: string;
	licence_url: string;
	attribution: string;
	retrieved: string;
}

export interface IeMeta {
	country: 'ie';
	name: string;
	built: string;
	data_through?: string;
	status_rule: string;
	results_loaded?: boolean;
	window_start?: string;
	recent_start?: string;
	results_through?: string;
	pop_asof?: string;
	ral_list?: string;
	groups: Group[];
	sources: IeSource[];
	counts: Record<string, number>;
}

export type Group = 'microbes' | 'lead' | 'dbp' | 'nitrate' | 'pfas' | 'pesticides' | 'chemical' | 'indicator';
export type RalReason = 'crypto' | 'disinfection' | 'ecoli' | 'thm' | 'pesticides' | 'hse' | 'aluminium' | 'turbidity' | 'audit';

export interface IeParam {
	parameter: string;
	group: Group;
	health?: boolean;
	/** Sampling dates in the window (several taps on one day count once). */
	n: number;
	n_over?: number;
	first?: string;
	last?: string;
	last_over?: string;
	last_pass?: string;
	/** Highest failing result, with its date. */
	worst?: number;
	worst_date?: string;
	unit?: string;
	limit?: number;
	/** Failed, then a later test of the same parameter passed. */
	resolved?: boolean;
	state: 'act' | 'watch' | 'ok';
}

export interface IeRal {
	name?: string;
	reasons?: RalReason[];
	action?: string;
	due?: string;
	pop?: number;
}

export interface IeZone {
	code: string;
	name: string;
	la: string;
	la_slug: string;
	county: string;
	wrz?: string;
	pop?: number;
	status: IeStatus;
	ral?: IeRal;
	n_days?: number;
	first?: string;
	last?: string;
	act_groups?: Group[];
	health_over_groups?: Group[];
	n_indicator_over?: number;
	params?: IeParam[];
}

export interface IeZoneHead {
	code: string;
	name: string;
	pop?: number;
	status: IeStatus;
	ral?: boolean;
	act_groups?: Group[];
}

export interface IeLa {
	slug: string;
	name: string;
	county: string;
	pop: number;
	n: Partial<Record<IeStatus, number>>;
	people: Partial<Record<IeStatus, number>>;
	zones: IeZoneHead[];
}

export interface IeOverview {
	las: Omit<IeLa, 'zones'>[];
	ral: (IeZoneHead & { la: string; reasons?: RalReason[]; due?: string })[];
}

export interface SearchItem {
	id: string;
	name: string;
	kind: 'zone' | 'county';
	sub: string;
}

export const STATUS_LABEL: Record<IeStatus, string> = {
	act: 'Needs attention',
	watch: 'Worth knowing',
	ok: 'No concerns on record',
	unknown: 'No recent tests'
};

export const GROUPS: Record<Group, { label: string; covers: string }> = {
	microbes: { label: 'Germs', covers: 'E. coli and enterococci' },
	lead: { label: 'Lead', covers: 'Lead, measured at the tap' },
	dbp: { label: 'Disinfection by-products', covers: 'Trihalomethanes (THMs), bromate, chlorate' },
	nitrate: { label: 'Nitrate and nitrite', covers: 'Nitrate and nitrite' },
	pfas: { label: 'PFAS', covers: '“Forever chemicals”; monitoring required from January 2026' },
	pesticides: { label: 'Pesticides', covers: 'Individual pesticides and their total' },
	chemical: { label: 'Other chemicals', covers: 'Arsenic, fluoride, copper and other chemicals with a health limit' },
	indicator: { label: 'Quality indicators', covers: 'Colour, cloudiness, taste, aluminium, iron, coliform bacteria and similar checks. Not health limits' }
};

/** The EPA's reasons for listing a supply, in plain words (EPA Remedial Action List page). */
export const RAL_REASONS: Record<RalReason, string> = {
	crypto: 'treatment is not adequate to remove Cryptosporidium, a parasite',
	disinfection: 'disinfection is not adequate',
	ecoli: 'E. coli or enterococci were found',
	thm: 'trihalomethanes (disinfection by-products) were above the standard',
	pesticides: 'pesticides were above the standard',
	hse: 'the HSE (Health Service Executive) raised concerns about treatment',
	aluminium: 'aluminium was above the standard',
	turbidity: 'cloudiness (turbidity) is not removed well enough',
	audit: 'an EPA audit found a lack of operational control at the treatment plant'
};

/** Which "What's in the water" card each RAL reason belongs on. */
export const RAL_GROUP: Partial<Record<RalReason, Group>> = {
	ecoli: 'microbes',
	thm: 'dbp',
	pesticides: 'pesticides',
	aluminium: 'indicator',
	turbidity: 'indicator'
};

export const LINKS = {
	notices: 'https://www.water.ie/?map=supply-and-service-updates',
	results: 'https://www.water.ie/help/water-quality/results/allresults',
	lead: 'https://www.water.ie/help/water-quality/lead-in-drinking-water',
	hseLead: 'https://healthservice.hse.ie/staff/information-healthcare-workers/hse-public-health/lead-in-drinking-water/',
	epa: 'https://www.epa.ie/environment-and-you/drinking-water/',
	ral: 'https://www.epa.ie/our-services/compliance--enforcement/drinking-water/remedial-action-list/',
	report: 'https://www.epa.ie/publications/compliance--enforcement/drinking-water/annual-drinking-water-reports/'
};

export const monthYearIe = (d: string | null | undefined): string =>
	d ? new Date(d + 'T00:00:00').toLocaleDateString('en-IE', { year: 'numeric', month: 'short' }) : '';

export const dateIe = (d: string | null | undefined): string =>
	d ? new Date(d + 'T00:00:00').toLocaleDateString('en-IE', { year: 'numeric', month: 'short', day: 'numeric' }) : '';

export const amount = (v: number | undefined, unit: string | undefined): string =>
	v == null ? '' : `${+v.toPrecision(4)}${unit ? ` ${unit}` : ''}`;

const list = (xs: string[]): string =>
	xs.length <= 1 ? (xs[0] ?? '') : `${xs.slice(0, -1).join(', ')} and ${xs[xs.length - 1]}`;

/** The bottom line for a zone. The level comes from the pipeline (ie_zone_summary.status). */
export function verdict(z: IeZone, m: IeMeta): Verdict {
	const level = z.status;
	const reasons: string[] = [];
	const gaps: string[] = [];
	const ps = z.params ?? [];
	const act = ps.filter((p) => p.state === 'act');
	const watchHealth = ps.filter((p) => p.state === 'watch' && p.health);
	const ind = ps.filter((p) => p.state === 'watch' && !p.health);
	const since = m.window_start?.slice(0, 4);

	if (z.ral) {
		const why = (z.ral.reasons ?? []).map((r) => RAL_REASONS[r]);
		reasons.push(`On the EPA’s Remedial Action List${m.ral_list ? ` (${m.ral_list})` : ''}: the EPA requires Uisce Éireann to fix this supply${why.length ? `, because ${list(why)}` : ''}.`);
		if (z.ral.due) reasons.push(`Planned fix: ${z.ral.action ?? 'action programme'}, due ${z.ral.due}.`);
	}
	for (const p of act) {
		reasons.push(`${p.parameter} failed its legal limit in ${monthYearIe(p.last_over)}${p.worst != null ? ` (${amount(p.worst, p.unit)}${p.limit != null ? `; limit ${amount(p.limit, p.unit)}` : ''})` : ''}, and no later test passed in this build’s results.`);
	}
	if (watchHealth.length) {
		reasons.push(`${list(watchHealth.map((p) => p.parameter))} failed a health limit at some point since ${since}; ${watchHealth.every((p) => p.resolved) ? 'later tests passed' : 'the failure was more than 12 months before the latest results'}.`);
	}
	if (ind.length) reasons.push(`${list(ind.map((p) => p.parameter))} failed ${plural(ind.length, 'an indicator check', 'indicator checks')}, which ${plural(ind.length, 'is', 'are')} not ${plural(ind.length, 'a health limit', 'health limits')}.`);
	if (!reasons.length && level === 'ok') reasons.push(`Every regulatory test since ${since} met its limit (${z.n_days} sampling ${plural(z.n_days ?? 0, 'date')}).`);

	if (!m.results_loaded) gaps.push('the EPA’s test results are not in this build, so only the Remedial Action List was checked');
	else if (!z.n_days) gaps.push(`no EPA test result for this zone since ${since}`);
	if (m.results_loaded && z.n_days && !ps.some((p) => p.group === 'pfas')) gaps.push('no PFAS result in the EPA data');
	gaps.push('household plumbing: lead in particular usually comes from pipes inside a building');

	const summary =
		level === 'act'
			? 'The EPA’s records show a current problem with this supply. Read what it is below, and check Uisce Éireann for any notice in force.'
			: level === 'watch'
				? 'The EPA’s records show a test failure in recent years. It is not necessarily a problem today; the details are below.'
				: level === 'ok'
					? 'Nothing in the EPA’s records points to a problem. That reflects what was tested and reported, not a guarantee about your own tap.'
					: m.results_loaded
						? 'There are no recent EPA test results for this zone, so there is nothing to go on either way. This is not the same as no concerns.'
						: 'This zone is not on the EPA’s Remedial Action List. Its test results are not in this build yet, so there is no bottom line either way.';
	return { level, title: STATUS_LABEL[level], summary, reasons, gaps };
}

/** Card state for one group: worst parameter state, the RAL reason, or unknown when untested. */
export function groupState(z: IeZone, g: Group): IeStatus {
	const ps = (z.params ?? []).filter((p) => p.group === g);
	const ral = (z.ral?.reasons ?? []).some((r) => RAL_GROUP[r] === g);
	if (ral || ps.some((p) => p.state === 'act')) return 'act';
	if (ps.some((p) => p.state === 'watch')) return 'watch';
	return ps.length ? 'ok' : 'unknown';
}
