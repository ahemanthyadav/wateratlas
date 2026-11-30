<script lang="ts">
	import StatusIcon from '$lib/components/StatusIcon.svelte';
	import { cardLine, date, GROUPS, limit, pname, result, type CaCard, type CaGroup } from '$lib/intl/ca';

	// A card per parameter group. With no `card`, the group has no result in the window.
	let { grp, card: c, since, latest }: { grp: CaGroup; card?: CaCard; since: string; latest: string } = $props();
	const g = $derived(GROUPS[grp]);
	const tone = $derived(c?.state ?? 'unknown');
	const isThm = $derived(c?.name === 'Trihalomethanes (total)');
</script>

<article class="card {tone}">
	<header>
		<StatusIcon {tone} size={22} />
		<h3>{g.label}{#if g.note}<span class="sub">{g.note}</span>{/if}</h3>
	</header>
	{#if grp === 'pfas'}
		<p class="line">Not in Ontario’s published test results, so there is no result either way. That is not the same as “below the limit”.</p>
	{:else if !c}
		<p class="line">No result since {since}. That is not the same as “below the standard”.</p>
	{:else}
		{#if c.date}
			<p class="value"><b class:over={c.over}>{result(c.rq, c.unit)}</b> <span class="meta">on {date(c.date)}</span></p>
			<p class="small">
				Latest {pname(c.name)}{grp === 'lead' ? ' in the system’s own water (not a household tap)' : ''}.
				Ontario standard: {limit(c.lim)}{c.over ? ' — not met' : isThm ? '' : ' — met'}.
				{#if isThm}The THM standard applies to a running annual average of quarterly results, so one result above it is not an exceedance by itself; the ministry’s flag decides.{/if}
			</p>
		{/if}
		<p class="line">{cardLine(c, since, latest)}</p>
		{#if c.n_over && c.over_names?.length && (grp === 'organics' || grp === 'other' || grp === 'byproducts' || grp === 'nitrate')}
			<p class="small">Over the standard: {c.over_names.map(pname).join(', ')}</p>
		{/if}
		{#if grp === 'lead'}
			<p class="small">Household-tap samples describe one building’s plumbing each. The standard is 10 µg/L.</p>
		{:else if grp === 'coliform'}
			<p class="small">Ontario’s standard is “not detectable”. Counted here as a warning sign, not as a health-based standard.</p>
		{:else if grp === 'bacteria'}
			<p class="small">The standard is “not detectable”.</p>
		{/if}
	{/if}
</article>

<style>
	.card { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); padding: 14px 15px; border-top: 3px solid var(--unknown); display: flex; flex-direction: column; }
	.card.ok { border-top-color: var(--ok); } .card.watch { border-top-color: var(--watch); } .card.act { border-top-color: var(--act); }
	header { display: flex; align-items: center; gap: 8px; }
	h3 { margin: 0; font-size: 15.5px; }
	.sub { display: block; font-weight: 400; font-size: 12px; color: var(--muted); }
	.value { margin: 10px 0 0; font-size: 18px; }
	.over { color: var(--act-ink); }
	.line { margin: 8px 0 0; font-size: 14px; }
	.small { font-size: 12px; color: var(--muted); margin: 6px 0 0; }
</style>
