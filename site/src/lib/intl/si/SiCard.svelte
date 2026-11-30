<script lang="ts">
	import StatusIcon from '$lib/components/StatusIcon.svelte';
	import { CARDS, cardLine, date, fmtNum, result, type SiCard, type SiCardKey } from '$lib/intl/si';

	// A card per parameter group. With no `card`, the group was not tested in the window.
	let { key, card: c, since }: { key: SiCardKey; card?: SiCard; since: string } = $props();
	const g = $derived(CARDS[key]);
	const tone = $derived(!c || c.state === 'info' ? 'unknown' : c.state);
</script>

<article class="card {tone}">
	<header>
		<StatusIcon {tone} size={22} />
		<h3>{g.label} <span class="sl" lang="sl">{g.sl}</span></h3>
	</header>
	{#if !c}
		<p class="line">Not tested since {since}. No result either way: that is not the same as “below the limit”.</p>
	{:else}
		<p class="value"><b class:over={c.over}>{result(c.q, c.value, c.unit)}</b> <span class="meta">on {date(c.date)}</span></p>
		<p class="small">
			Latest {c.name}.
			{#if c.limited}{key === 'coliforms' ? 'Indicator value' : 'Legal limit'}: {c.lim}{c.over ? ' — not met' : ' — met'}.{:else if c.lim}Legal limit {c.lim}; it did not apply on that date.{:else}No legal limit for this parameter.{/if}
		</p>
		<p class="line">{cardLine(c, since)}</p>
		{#if c.over_names?.length && c.n_params > 1}
			<p class="small">{key === 'coliforms' ? 'Found' : 'Over the limit'}: {c.over_names.join(', ')}</p>
		{/if}
		{#if c.found?.length && c.n_params > 1}
			<p class="small">Measured above the reporting limit: {c.found.map((f) => `${f.name}: up to ${fmtNum(f.max)} ${f.unit}`).join('; ')}.</p>
		{:else if c.n_params > 1 && (key === 'pfas' || key === 'pesticides')}
			<p class="small">{c.n_params} substances measured; none above the lab’s reporting limit.</p>
		{/if}
		{#if key === 'lead'}
			<p class="small">Measured at a tap inside a building; a high result can come from that building’s pipes. The limit drops to 5 µg/L in 2036.</p>
		{:else if key === 'pfas'}
			<p class="small">The limit for the sum of 20 PFAS (0.10 µg/L) applies from 1 January 2026; earlier samples were measured without one.</p>
		{:else if key === 'bacteria' || key === 'coliforms'}
			<p class="small">The limit is zero per 100 mL{key === 'coliforms' ? ' (colony count at 36 °C: 100 per mL); these are indicators, not health limits' : ' for each'}.</p>
		{/if}
	{/if}
</article>

<style>
	.card { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); padding: 14px 15px; border-top: 3px solid var(--unknown); display: flex; flex-direction: column; }
	.card.ok { border-top-color: var(--ok); } .card.watch { border-top-color: var(--watch); } .card.act { border-top-color: var(--act); }
	header { display: flex; align-items: center; gap: 8px; }
	h3 { margin: 0; font-size: 15.5px; }
	.sl { display: block; font-weight: 400; font-size: 12px; color: var(--muted); }
	.value { margin: 10px 0 0; font-size: 17px; }
	.over { color: var(--act-ink); }
	.line { margin: 8px 0 0; font-size: 14px; }
	.small { font-size: 12px; color: var(--muted); margin: 6px 0 0; }
</style>
