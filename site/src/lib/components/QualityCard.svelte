<script lang="ts">
	import { bySlug } from '$lib/contaminants';
	import { monthYear, plural } from '$lib/format';
	import type { Quality } from '$lib/types';
	import LevelBar from './LevelBar.svelte';
	import StatusIcon from './StatusIcon.svelte';

	let { row: q, sinceYear }: { row: Quality; sinceYear: string } = $props();
	const ex = $derived(bySlug(q.k));

	// One plain sentence saying what the record shows for this contaminant.
	const line = $derived.by(() => {
		if (q.open) return `${q.open} ${plural(q.open, 'violation')} not yet resolved${q.last ? ` (latest ${monthYear(q.last)})` : ''}.`;
		if (q.n) return `${q.n} ${plural(q.n, 'violation')} since ${sinceYear}, now resolved${q.last ? ` (latest ${monthYear(q.last)})` : ''}.`;
		if (q.k === 'lead') return q.state === 'unknown' ? 'No lead result reported in the last five years.' : q.state === 'act' ? 'Above the action level: the utility must act, and you should too.' : 'Under the action level. No amount of lead is considered safe.';
		if (q.k === 'pfas') {
			if (q.state === 'unknown') return 'This utility was not in the national testing round, so there is no result either way.';
			if (q.state === 'watch') return 'PFOA or PFOS was measured above the 4 ppt federal limit.';
			return q.detected ? `${q.detected} PFAS ${plural(q.detected, 'chemical')} found, below the federal limits.` : 'Tested; none detected.';
		}
		return `No violations since ${sinceYear}.`;
	});
	const old = $derived(q.levels?.some((l) => l.basis === 'average'));
</script>

<article class="card {q.state}">
	<header>
		<StatusIcon tone={q.state} size={22} />
		<h3>{q.label}</h3>
	</header>
	<p class="line">{line}</p>
	{#if q.names?.length}<p class="small">{q.names.join(', ')}</p>{/if}
	{#each q.levels ?? [] as l (l.name)}<LevelBar level={l} />{/each}
	{#if old}<p class="small note">Measured levels are from EPA’s most recent national release (2012–2019).</p>{/if}
	{#if ex}<a class="more" href="/contaminants/{ex.slug}">What it is and what to do →</a>{/if}
</article>

<style>
	.card { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); padding: 14px 15px; border-top: 3px solid var(--unknown); display: flex; flex-direction: column; }
	.card.ok { border-top-color: var(--ok); } .card.watch { border-top-color: var(--watch); } .card.act { border-top-color: var(--act); }
	header { display: flex; align-items: center; gap: 8px; }
	h3 { margin: 0; font-size: 15.5px; }
	.line { margin: 8px 0 0; font-size: 14px; }
	.small { font-size: 12px; color: var(--muted); margin: 6px 0 0; }
	.note { margin-top: 10px; }
	.more { margin-top: auto; padding-top: 12px; font-size: 13px; font-weight: 600; text-decoration: none; }
	.more:hover { text-decoration: underline; }
</style>
