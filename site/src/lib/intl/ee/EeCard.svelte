<script lang="ts">
	import StatusIcon from '$lib/components/StatusIcon.svelte';
	import { cardLine, date, GROUPS, pname, pnameEn, result, type EeCard, type EeGroup } from '$lib/intl/ee';

	// A card per parameter group. With no `card`, the group was not tested in the window.
	let { grp, card: c, sinceYear }: { grp: EeGroup; card?: EeCard; sinceYear: string } = $props();
	const g = $derived(GROUPS[grp]);
</script>

<article class="card {c?.state ?? 'unknown'}">
	<header>
		<StatusIcon tone={c?.state ?? 'unknown'} size={22} />
		<h3>{g.label} <span class="et" lang="et">{g.et}</span></h3>
	</header>
	{#if !c}
		<p class="line">Not tested since {sinceYear}. No result either way: that is not the same as “below the limit”.</p>
	{:else}
		{#if c.date}
			<p class="value"><b class:over={c.fail}>{result(c.rq, c.unit)}</b> <span class="meta">on {date(c.date)}</span></p>
			<p class="small">Latest {pname(c.name)}{c.point ? `, at ${c.point}` : ''}. {grp === 'radio' ? 'Screening value' : 'Legal limit'}: {c.lim ?? 'not stated'}{c.fail ? ' — not met' : ' — met'}.</p>
		{:else if c.n_params}
			<p class="small">{c.n_params} {c.n_params === 1 ? 'parameter' : 'parameters'} tested.</p>
		{/if}
		<p class="line">{cardLine(c, sinceYear)}</p>
		{#if c.n_over && c.over_names?.length && grp !== 'lead' && grp !== 'arsenic' && grp !== 'fluoride'}
			<p class="small">{grp === 'radio' ? 'Over the screening value' : 'Failed'}: {c.over_names.map(pnameEn).join(', ')}</p>
		{/if}
		{#if grp === 'lead'}
			<p class="small">Lead is often measured at a consumer’s tap; a high result usually points to that building’s pipes. The limit drops to 5 µg/l in 2036.</p>
		{:else if grp === 'pfas'}
			<p class="small">The PFAS limits apply from 12 January 2026.</p>
		{:else if grp === 'bacteria'}
			<p class="small">The limit is zero per 100 ml for each.</p>
		{:else if grp === 'radio'}
			<p class="small">A screening value (parameetri kontrollväärtus), not a limit: above it, the authorities assess whether action is needed.</p>
		{/if}
	{/if}
</article>

<style>
	.card { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); padding: 14px 15px; border-top: 3px solid var(--unknown); display: flex; flex-direction: column; }
	.card.ok { border-top-color: var(--ok); } .card.watch { border-top-color: var(--watch); } .card.act { border-top-color: var(--act); }
	header { display: flex; align-items: center; gap: 8px; }
	h3 { margin: 0; font-size: 15.5px; }
	.et { display: block; font-weight: 400; font-size: 12px; color: var(--muted); }
	.value { margin: 10px 0 0; font-size: 18px; }
	.over { color: var(--act-ink); }
	.line { margin: 8px 0 0; font-size: 14px; }
	.small { font-size: 12px; color: var(--muted); margin: 6px 0 0; }
</style>
