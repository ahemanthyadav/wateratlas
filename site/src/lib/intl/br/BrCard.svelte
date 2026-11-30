<script lang="ts">
	import StatusIcon from '$lib/components/StatusIcon.svelte';
	import { num } from '$lib/format';
	import { cardLine, GROUPS, limit, pname, pnameEn, POINT, result, SRC, when, type BrCard, type BrGroup } from '$lib/intl/br';

	// A card per parameter group. With no `card`, the group was not tested in the window.
	let { grp, card: c, sinceYear }: { grp: BrGroup; card?: BrCard; sinceYear: string } = $props();
	const g = $derived(GROUPS[grp]);
	const nameShort = (s: string | undefined) => {
		const n = pname(s);
		return n.length > 60 ? n.slice(0, 57) + '…' : n;
	};
</script>

<article class="card {c?.state ?? 'unknown'}">
	<header>
		<StatusIcon tone={c?.state ?? 'unknown'} size={22} />
		<h3>{g.label} <span class="pt" lang="pt-BR">{g.pt}</span></h3>
	</header>
	{#if !c}
		<p class="line">Not tested since {sinceYear}. No result either way: that is not the same as “below the limit”.</p>
	{:else}
		{#if c.date}
			<p class="value"><b class:over={c.over}>{result(c.rq, c.unit, c.monthly)}</b> <span class="meta">{when(c.date, c.monthly)}</span></p>
			<p class="small">
				Latest {c.monthly ? 'monthly count' : 'result'}{grp === 'bacteria' || grp === 'fluoride' ? '' : `: ${nameShort(c.name)}`}
				({c.src ? SRC[c.src] : ''}{c.point ? `, ${POINT[c.point]}` : ''}).
				Legal limit: {limit(c.vmp, c.unit, c.name)}{c.monthly ? '' : c.over ? ' — not met' : ' — met'}.
			</p>
		{/if}
		{#if grp === 'byproducts' && c.avg12 != null}
			<p class="small">12-month average of {pnameEn(c.avg_name)}: {c.avg12} {c.unit ?? ''} (limit {c.avg_vmp}); compliance is judged on this average.</p>
		{/if}
		<p class="line">{cardLine(c, sinceYear)}</p>
		{#if c.n_over && c.over_names?.length && (grp === 'pesticides' || grp === 'other' || grp === 'byproducts' || grp === 'nitrate')}
			<p class="small">Over the limit: {c.over_names.map(pnameEn).join(', ')}</p>
		{/if}
		{#if c.odd}<p class="small">At least one result is more than 100 times the limit, which often means a unit was entered wrongly in the source.</p>{/if}
		{#if grp === 'bacteria'}
			<p class="small">{num(c.n)} samples, most of them counted in the operator’s monthly reports. E. coli must be absent in every 100 mL sample.</p>
		{:else if grp === 'lead'}
			<p class="small">Most lead tests are taken at the treatment outlet or in the network, not at your tap; a building’s own pipes are not described.</p>
		{:else if grp === 'fluoride'}
			<p class="small">The limit is the legal maximum of Portaria GM/MS 888/2021; operators also report fluoride against lower target ranges, which are not used here.</p>
		{/if}
	{/if}
</article>

<style>
	.card { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); padding: 14px 15px; border-top: 3px solid var(--unknown); display: flex; flex-direction: column; }
	.card.ok { border-top-color: var(--ok); } .card.watch { border-top-color: var(--watch); } .card.act { border-top-color: var(--act); }
	header { display: flex; align-items: center; gap: 8px; }
	h3 { margin: 0; font-size: 15.5px; }
	.pt { display: block; font-weight: 400; font-size: 12px; color: var(--muted); }
	.value { margin: 10px 0 0; font-size: 18px; }
	.over { color: var(--act-ink); }
	.line { margin: 8px 0 0; font-size: 14px; }
	.small { font-size: 12px; color: var(--muted); margin: 6px 0 0; }
</style>
