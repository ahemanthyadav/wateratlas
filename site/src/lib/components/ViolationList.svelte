<script lang="ts">
	import { explainerFor } from '$lib/contaminants';
	import { monthYear, title } from '$lib/format';
	import type { Violation } from '$lib/types';
	let { viols }: { viols: Violation[] } = $props();
</script>

<ul class="viols">
	{#each viols as v, i (i)}
		{@const ex = explainerFor(v.code)}
		<li>
			{#if ex}<a href="/contaminants/{ex.slug}">{title(v.what ?? v.kind ?? 'Violation')}</a>{:else}{title(v.what ?? v.kind ?? 'Violation')}{/if}
			{#if v.kind && v.what && v.kind !== v.what}<span class="meta"> ({v.kind})</span>{/if}
			— {monthYear(v.date)};
			{#if v.fixed}fixed {monthYear(v.fixed)}{:else if v.status === 'Resolved' || v.status === 'Archived'}resolved{:else}<b>not yet resolved</b>{/if}
			{#if v.paperwork}<span class="badge info">paperwork deadline</span>{/if}
			{#if v.new}<span class="badge warn">new this quarter</span>{/if}
		</li>
	{/each}
</ul>

<style>
	.viols { margin: 0; padding-left: 18px; }
	li { margin-bottom: 4px; }
	.meta { color: var(--muted); font-size: 13px; }
</style>
