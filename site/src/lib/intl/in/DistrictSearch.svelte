<script lang="ts">
	// Filters the published district list in the browser. Nothing typed here is sent anywhere.
	import type { SearchItem } from '$lib/intl/in';
	import PostcodeHits from '$lib/intl/PostcodeHits.svelte';

	let { items }: { items: SearchItem[] } = $props();
	let q = $state('');
	let matched = $state(false);

	const norm = (s: string) => s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^a-z0-9 ]/g, ' ');
	const hits = $derived.by(() => {
		const t = norm(q).trim();
		if (t.length < 2) return [];
		const words = t.split(/\s+/);
		return items
			.filter((i) => words.every((w) => norm(`${i.name} ${i.sub}`).includes(w)))
			.sort((a, b) => Number(!norm(a.name).startsWith(words[0])) - Number(!norm(b.name).startsWith(words[0]))
				|| Number(a.kind === 'district') - Number(b.kind === 'district'))
			.slice(0, 12);
	});
	const href = (i: SearchItem) => (i.kind === 'district' ? `/in/district/${i.id}` : `#st-${i.id}`);
</script>

<div class="search">
	<label for="in-q">Find a district or PIN code</label>
	<input id="in-q" type="search" bind:value={q} placeholder="District, state or PIN code, e.g. Nagaur or 341001" autocomplete="off" />
	<PostcodeHits cc="in" {q} bind:matched />
	{#if hits.length}
		<ul>
			{#each hits as i (i.kind + i.id)}
				<li><a href={href(i)}><b>{i.name}</b> <span class="meta">{i.kind === 'district' ? `district · ${i.sub}` : 'state or union territory'}</span></a></li>
			{/each}
		</ul>
	{:else if q.trim().length >= 2 && !matched}
		<p class="note">No match. Names follow Survey of India’s district map; districts created recently may still be part of the district they were carved from.</p>
	{/if}
</div>

<style>
	.search { margin: 14px 0; }
	label { display: block; font-weight: 600; margin-bottom: 6px; }
	input { width: 100%; font: inherit; padding: 10px 12px; border: 1px solid var(--border-strong); border-radius: var(--radius); background: var(--surface); color: var(--ink); }
	ul { list-style: none; padding: 0; margin: 6px 0 0; border: 1px solid var(--line); border-radius: var(--radius); background: var(--surface); }
	li { margin: 0 !important; border-bottom: 1px solid var(--line); }
	li:last-child { border-bottom: 0; }
	li a { display: block; padding: 8px 12px; text-decoration: none; color: var(--ink); }
	li a:hover { background: var(--tint); }
</style>
