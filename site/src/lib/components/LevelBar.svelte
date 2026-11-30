<script lang="ts">
	import type { Level } from '$lib/types';
	// A measured value on a track with the legal limit marked. The scale runs to
	// 1.5x the limit so "under" and "over" are both readable at a glance.
	let { level: l }: { level: Level } = $props();

	const fmt = (n: number) => (n === 0 ? '0' : n < 1 ? n.toFixed(2).replace(/0$/, '') : n < 10 ? n.toFixed(1).replace(/\.0$/, '') : String(Math.round(n)));
	const top = $derived(l.limit ? Math.max(l.limit * 1.5, l.v * 1.08) : Math.max(l.v * 1.5, 1));
	const pos = (n: number) => Math.min(100, (n / top) * 100);
	const over = $derived(l.limit != null && l.v > l.limit);
	const basis = $derived(
		l.basis === 'average' ? `average of ${l.n} ${l.n === 1 ? 'test' : 'tests'} in ${l.when}`
			: l.basis === 'highest' ? `highest of ${l.n} samples${l.when ? `, through ${l.when}` : ''}`
				: `latest result${l.when ? `, ${l.when}` : ''}`
	);
</script>

<div class="level">
	<div class="row">
		<span class="name">{l.name}</span>
		<span class="val" class:over><b>{fmt(l.v)}</b> {l.unit}</span>
	</div>
	{#if l.limit != null}
		<div class="track" role="img" aria-label="{l.name}: {fmt(l.v)} {l.unit}, legal limit {fmt(l.limit)} {l.unit}">
			<div class="fill" class:over style:width="{Math.max(pos(l.v), l.v > 0 ? 1.5 : 0)}%"></div>
			<div class="limit" style:left="{pos(l.limit)}%"></div>
		</div>
	{/if}
	<div class="row small">
		<span>{basis}{#if l.vmax != null && l.basis === 'average' && l.vmax > l.v}; highest {fmt(l.vmax)}{/if}</span>
		<span class="lim">{#if l.limit != null}limit {fmt(l.limit)}{:else}no federal limit{/if}</span>
	</div>
</div>

<style>
	.level { margin-top: 10px; }
	.row { display: flex; justify-content: space-between; gap: 10px; align-items: baseline; }
	.name { font-size: 13.5px; }
	.val { font-size: 13.5px; font-variant-numeric: tabular-nums; white-space: nowrap; }
	.val b { font-size: 17px; }
	.val.over { color: var(--act-ink); }
	.track { position: relative; height: 8px; border-radius: 4px; background: var(--track); margin: 5px 0 4px; }
	.fill { height: 100%; border-radius: 4px; background: var(--accent); }
	.fill.over { background: var(--act); }
	.limit { position: absolute; top: -3px; bottom: -3px; width: 2px; background: var(--ink); border-radius: 1px; }
	.small { font-size: 12px; color: var(--muted); }
	.lim { white-space: nowrap; }
</style>
