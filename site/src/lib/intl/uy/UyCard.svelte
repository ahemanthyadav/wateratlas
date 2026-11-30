<script lang="ts">
	import StatusIcon from '$lib/components/StatusIcon.svelte';
	import { cardLine, cardValue, type UyCard, type UyMeta, type UyParamInfo } from '$lib/intl/uy';

	// A card per parameter. With no `card`, OSE's file has no result for it in this town.
	let { info, card: c, meta }: { info: UyParamInfo; card?: UyCard; meta: UyMeta } = $props();
	const state = $derived(c?.state ?? 'unknown');
</script>

<article class="card {state}">
	<header>
		<StatusIcon tone={state} size={22} />
		<h3>{info.label} <span class="es" lang="es">{info.label_es}</span></h3>
	</header>
	{#if !c}
		<p class="line">OSE’s file has no {info.label.toLowerCase()} result for this town. Not tested is not the same as within the limit.</p>
	{:else}
		{#if c.last}
			<p class="value"><b class:over={!!c.n_over_last}>{cardValue(c)}</b> <span class="meta">in {c.last}</span></p>
		{/if}
		<p class="small">Legal limit: {info.lim} <span lang="es">({info.lim_es})</span>.</p>
		<p class="line">{cardLine(c, meta)}</p>
		{#if info.grp === 'appearance'}
			<p class="small">Appearance only: does not change the bottom line.</p>
		{/if}
	{/if}
	<p class="src">{info.lim_source}</p>
</article>

<style>
	.card { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); padding: 14px 15px; border-top: 3px solid var(--unknown); display: flex; flex-direction: column; }
	.card.ok { border-top-color: var(--ok); } .card.watch { border-top-color: var(--watch); } .card.act { border-top-color: var(--act); }
	header { display: flex; align-items: center; gap: 8px; }
	h3 { margin: 0; font-size: 15.5px; }
	.es { display: block; font-weight: 400; font-size: 12px; color: var(--muted); }
	.value { margin: 10px 0 0; font-size: 16px; }
	.over { color: var(--act-ink); }
	.line { margin: 8px 0 0; font-size: 14px; }
	.small { font-size: 12px; color: var(--muted); margin: 6px 0 0; }
	.src { font-size: 11px; color: var(--muted); margin: auto 0 0; padding-top: 8px; }
</style>
