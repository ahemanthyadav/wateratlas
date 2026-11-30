<script lang="ts">
	import StatusIcon from '$lib/components/StatusIcon.svelte';
	import { cardLine, GROUPS, limit, month, result, type ClCard, type ClGroup } from '$lib/intl/cl';

	// A card per parameter group. With no `card`, the group is not in the file for this service.
	let { grp, card: c, since }: { grp: ClGroup; card?: ClCard; since: string } = $props();
	const g = $derived(GROUPS[grp]);
	const tested = $derived(!!c && (c.n_tests ?? 0) > 0);
</script>

<article class="card {c?.status ?? 'unknown'}">
	<header>
		<StatusIcon tone={c?.status ?? 'unknown'} size={22} />
		<h3>{g.label} <span class="es" lang="es">{g.es}</span></h3>
	</header>
	{#if !c}
		<p class="line">Not in the published files for this service area.</p>
	{:else}
		{#if tested && c.month}
			<p class="value"><b class:over={c.verdict === 'fail'}>{result(c.value, c.text, c.unit)}</b> <span class="meta">{month(c.month)}</span></p>
			<p class="small">{c.n_params > 1 ? `${c.name}, latest` : 'Latest'} monthly average. Limit: {limit(c.lim, c.unit)}{c.verdict === 'fail' ? ' — not met' : ' — met'}.</p>
		{/if}
		<p class="line">{cardLine(c, since)}</p>
		{#if g.indicator}
			<p class="small">An indicator, not a health limit.</p>
		{:else if grp === 'lead'}
			<p class="small">Chile’s limit is 0.05 mg/L. The EU limit is 0.01 mg/L, as is the one in a draft revision of NCh409/1 put to public consultation in 2025, which is not in force.</p>
		{:else if grp === 'bacteria'}
			<p class="small">Results are “absent” or “present” for the month’s samples.</p>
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
