<script lang="ts">
	import StatusIcon from '$lib/components/StatusIcon.svelte';
	import type { NzCardData } from '$lib/intl/nz';

	// One group of records on a supply page: a count of notifications or the state of a
	// treatment barrier for the year, with the limit it is measured against.
	let { card: c }: { card: NzCardData } = $props();
</script>

<article class="card {c.tone}">
	<header>
		<StatusIcon tone={c.tone} size={22} />
		<h3>{c.label}</h3>
	</header>
	<p class="value"><b>{c.value}</b></p>
	{#if c.limit}<p class="small">Limit: {c.limit}</p>{/if}
	<p class="line">{c.line}</p>
	{#each c.notes as n (n)}<p class="small">{n}</p>{/each}
</article>

<style>
	.card { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); padding: 14px 15px; border-top: 3px solid var(--unknown); display: flex; flex-direction: column; }
	.card.ok { border-top-color: var(--ok); } .card.watch { border-top-color: var(--watch); } .card.act { border-top-color: var(--act); }
	header { display: flex; align-items: center; gap: 8px; }
	h3 { margin: 0; font-size: 15.5px; }
	.value { margin: 10px 0 0; font-size: 16.5px; }
	.line { margin: 8px 0 0; font-size: 14px; }
	.small { font-size: 12px; color: var(--muted); margin: 6px 0 0; }
</style>
