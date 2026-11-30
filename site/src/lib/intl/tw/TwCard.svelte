<script lang="ts">
	import StatusIcon from '$lib/components/StatusIcon.svelte';
	import { cardLine, date, GROUPS, limit, month, result, type TwCard, type TwGroup } from '$lib/intl/tw';

	// A card per parameter group. With no `card`, the group was not tested in the window.
	let { grp, card: c, since, recent, pfasFrom }: { grp: TwGroup; card?: TwCard; since: string; recent: string; pfasFrom: string } = $props();
	const g = $derived(GROUPS[grp]);
</script>

<article class="card {c?.state ?? 'unknown'}">
	<header>
		<StatusIcon tone={c?.state ?? 'unknown'} size={22} />
		<h3>{g.label} <span class="zh" lang="zh-Hant">{g.zh}</span></h3>
	</header>
	{#if !c}
		<p class="line">Not tested in this township since {since}. No result either way: that is not the same as “below the limit”.</p>
	{:else}
		{#if c.date && c.rq}
			<p class="value"><b class:over={c.over}>{result(c.rq, c.unit)}</b> <span class="meta">on {date(c.date)}</span></p>
			<p class="small">Latest result for {c.name}. Standard: {limit(c.lim, c.unit)}{c.over ? ' — not met' : ' — met'}.{#if c.max_value != null && c.max_date && c.max_date !== c.date} Highest since {since}: {c.max_value} {c.unit} on {date(c.max_date)}.{/if}</p>
		{/if}
		<p class="line">{cardLine(c, since, recent)}</p>
		{#if c.n_over && c.over_names?.length && grp !== 'lead' && grp !== 'arsenic' && grp !== 'indicators'}
			<p class="small">Outside the standard: {c.over_names.join(', ')}</p>
		{/if}
		{#if grp === 'lead'}
			<p class="small">Samples are taken at taps; lead usually comes from a building’s own pipes and fittings, so a result describes that tap.</p>
		{:else if grp === 'bacteria'}
			<p class="small">Two standards: the coliform group (6 per 100 mL) and the total bacterial count (100 per mL).</p>
		{:else if grp === 'pfas'}
			<p class="small">Taiwan’s PFAS standards (PFOA+PFOS 50 ng/L, PFOS+PFHxS 70 ng/L) apply from {month(pfasFrom)}; until then a result over them is “worth knowing”, not “needs attention”.</p>
		{:else if grp === 'indicators'}
			<p class="small">Turbidity, colour, free chlorine, pH, iron, manganese, hardness and similar. They do not set “needs attention”.</p>
		{/if}
	{/if}
</article>

<style>
	.card { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); padding: 14px 15px; border-top: 3px solid var(--unknown); display: flex; flex-direction: column; }
	.card.ok { border-top-color: var(--ok); } .card.watch { border-top-color: var(--watch); } .card.act { border-top-color: var(--act); }
	header { display: flex; align-items: center; gap: 8px; }
	h3 { margin: 0; font-size: 15.5px; }
	.zh { display: block; font-weight: 400; font-size: 12px; color: var(--muted); }
	.value { margin: 10px 0 0; font-size: 18px; }
	.over { color: var(--act-ink); }
	.line { margin: 8px 0 0; font-size: 14px; }
	.small { font-size: 12px; color: var(--muted); margin: 6px 0 0; }
</style>
