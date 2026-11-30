import { monthYear, plural, title } from './format';
import type { Status, SystemFlags } from './types';

export type Tone = 'act' | 'watch' | 'ok' | 'unknown';

export const STATUS_TITLE: Record<Tone, string> = {
	act: 'Needs attention',
	watch: 'Worth knowing',
	ok: 'No concerns on record',
	unknown: 'No recent tests'
};

export const STATUS_SHORT: Record<Tone, string> = {
	act: 'Needs attention',
	watch: 'Worth knowing',
	ok: 'No concerns',
	unknown: 'No recent tests'
};

export interface Verdict {
	/** 'unknown' is only used by the non-US sections, for places with no recent tests. */
	level: Tone;
	title: string;
	/** One sentence a person can act on. */
	summary: string;
	/** What the verdict rests on, most important first. */
	reasons: string[];
	/** What the record does not cover. */
	gaps: string[];
}

const names = (items: (string | undefined)[], max = 3): string => {
	const uniq = [...new Set(items.filter(Boolean).map((s) => title(s)))];
	return uniq.slice(0, max).join(', ') + (uniq.length > max ? ` and ${uniq.length - max} more` : '');
};

/** The bottom line for a utility. The level comes from the pipeline
 *  (system_summary.status); this turns the underlying flags into sentences. */
export function verdict(s: SystemFlags, sinceYear: string): Verdict {
	const level: Status = s.status ?? 'ok';
	const reasons: string[] = [];
	const gaps: string[] = [];
	const viols = (s.viols ?? []).filter((v) => !v.paperwork);
	const open = viols.filter((v) => v.status === 'Unaddressed' || v.status === 'Addressed');
	const mcl = viols.filter((v) => v.cat === 'MCL' || v.cat === 'MRDL');
	const tt = (s.hb5_n ?? 0) - (s.mcl5_n ?? 0);

	if (s.open_hb_n) {
		reasons.push(`${s.open_hb_n} health-based ${plural(s.open_hb_n, 'violation')} not yet resolved${open.length ? `: ${names(open.map((v) => v.what))}` : ''}.`);
	}
	if (s.lead_over) reasons.push(`The latest lead result, ${s.pb90_ppb} ppb, is above the 15 ppb action level.`);
	if (s.mcl5_n) {
		const last = mcl[0]?.date;
		reasons.push(`Went over a legal contaminant limit ${s.mcl5_n} ${plural(s.mcl5_n, 'time')} since ${sinceYear}${mcl.length ? ` (${names(mcl.map((v) => v.what))})` : ''}${last ? `; most recently ${monthYear(last)}` : ''}.`);
	}
	if (tt > 0) reasons.push(`${tt} treatment ${plural(tt, 'violation')} since ${sinceYear} — a required safeguard was not met.`);
	if (s.pfas_over) reasons.push('PFOA or PFOS was measured above the 4 ppt federal limit.');

	if (!reasons.length) reasons.push(`No health-based violations since ${sinceYear}.`);
	if (s.pb90_ppb != null && !s.lead_over) reasons.push(`Lead is under the action level (${s.pb90_ppb} ppb).`);
	if (s.pfas_tested && !s.pfas_over) reasons.push(s.pfas_detected ? 'PFAS found, below the federal limits.' : 'Tested for PFAS; none detected.');

	if (s.pb90_ppb == null) gaps.push('no recent lead result on record');
	if (!s.pfas_tested) gaps.push('not tested for PFAS in the national round');

	const summary =
		level === 'act'
			? 'Regulators’ records show a current problem. Read what it is below, and see the steps you can take.'
			: level === 'watch'
				? 'Regulators’ records show a finding in the last five years. It is not necessarily a problem today; the details are below.'
				: 'Nothing in regulators’ records points to a problem. That reflects what was tested and reported, not a guarantee about your own tap.';
	return { level, title: STATUS_TITLE[level], summary, reasons, gaps };
}

export interface Badge { tone: Tone; text: string }

/** Short specifics shown next to the status chip in lists. */
export function badges(s: SystemFlags): Badge[] {
	const b: Badge[] = [];
	if (s.open_hb_n) b.push({ tone: 'act', text: 'Unresolved violation' });
	if (s.lead_over) b.push({ tone: 'act', text: 'Lead above action level' });
	if (s.mcl5_n) b.push({ tone: 'watch', text: `Over a legal limit ×${s.mcl5_n}` });
	if ((s.hb5_n ?? 0) > (s.mcl5_n ?? 0)) b.push({ tone: 'watch', text: 'Treatment violation' });
	if (s.pfas_over) b.push({ tone: 'watch', text: 'PFAS above 4 ppt' });
	return b;
}
