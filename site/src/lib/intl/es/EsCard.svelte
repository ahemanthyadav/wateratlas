<script lang="ts">
	import StatusIcon from '$lib/components/StatusIcon.svelte';
	import { cardLine, date, GROUPS, limit, value, type EsCard, type EsGroup } from '$lib/intl/es';

	// A card per parameter group. With no `card`, the group was not tested in the window.
	let { grp, card: c, range }: { grp: EsGroup; card?: EsCard; range: string } = $props();
	const g = $derived(GROUPS[grp]);
</script>

<article class="card {c?.state ?? 'unknown'}">
	<header>
		<StatusIcon tone={c?.state ?? 'unknown'} size={22} />
		<h3>{g.label} <span class="es" lang="es">{g.es}</span></h3>
	</header>
	{#if !c}
		<p class="line">Not tested in {range}. No result either way: that is not the same as “below the limit”.</p>
	{:else}
		{#if c.date}
			<p class="value"><b class:over={c.over}>{value(c.value, c.unit)}</b> <span class="meta">on {date(c.date)}</span></p>
			<p class="small">Latest {c.name}. Legal limit: {limit(c.lim, c.unit)}{c.over ? ' — not met' : ' — met'}.</p>
		{:else if c.last_test}
			<p class="small">Latest test {date(c.last_test)}.</p>
		{/if}
		<p class="line">{cardLine(c, range)}</p>
		{#if (c.n_over || c.n_cond || c.n_cond_dbp) && c.over_names?.length && grp !== 'lead' && grp !== 'arsenic'}
			<p class="small">Above a limit: {c.over_names.join(', ')}</p>
		{/if}
		{#if c.n_cond_dbp}
			<p class="small">Chlorate or chlorite was between 0.25 and 0.70 mg/L {c.n_cond_dbp} {c.n_cond_dbp === 1 ? 'time' : 'times'}: 0.70 mg/L is the limit where chlorine dioxide or hypochlorite is used, as in most networks.</p>
		{/if}
		{#if grp === 'lead'}
			<p class="small">Limit 10 µg/L until January 2030, then 5 µg/L. Lead usually comes from a building’s own pipes.</p>
		{:else if grp === 'pfas'}
			<p class="small">Each of these four had a limit of 0.07 µg/L until January 2026; since then the sum of 20 PFAS must be 0.10 µg/L or less.</p>
		{:else if grp === 'bacteria'}
			<p class="small">The limit is zero per 100 mL for each.</p>
		{/if}
	{/if}
</article>

<style>
	.card { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); padding: 14px 15px; border-top: 3px solid var(--unknown); display: flex; flex-direction: column; }
	.card.ok { border-top-color: var(--ok); } .card.watch { border-top-color: var(--watch); } .card.act { border-top-color: var(--act); }
	header { display: flex; align-items: center; gap: 8px; }
	h3 { margin: 0; font-size: 15.5px; }
	.es { display: block; font-weight: 400; font-size: 12px; color: var(--muted); }
	.value { margin: 10px 0 0; font-size: 18px; }
	.over { color: var(--act-ink); }
	.line { margin: 8px 0 0; font-size: 14px; }
	.small { font-size: 12px; color: var(--muted); margin: 6px 0 0; }
</style>
