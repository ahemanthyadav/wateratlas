<script lang="ts">
	// Searches the published list in the browser. Nothing typed here is sent anywhere.
	import { dataUrl } from '$lib/data';
	import type { SearchItem } from '$lib/intl/ie';

	let q = $state('');
	let items = $state<SearchItem[] | null>(null);
	let failed = $state(false);

	async function load() {
		if (items || failed) return;
		try {
			const r = await fetch(dataUrl('intl/ie/search.json'));
			items = r.ok ? await r.json() : [];
		} catch {
			failed = true;
		}
	}

	const norm = (s: string) => s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');
	const hits = $derived.by(() => {
		const t = norm(q.trim());
		if (!items || t.length < 2) return [];
		const words = t.split(/\s+/);
		return items
			.filter((i) => {
				const hay = norm(`${i.name} ${i.sub} ${i.id}`);
				return words.every((w) => hay.includes(w));
			})
			.sort((a, b) => Number(!norm(a.name).startsWith(words[0])) - Number(!norm(b.name).startsWith(words[0])) || (a.kind === 'county' ? -1 : 0))
			.slice(0, 12);
	});
	const href = (i: SearchItem) => (i.kind === 'zone' ? `/ie/zone/${i.id}` : `/ie/county/${i.id}`);
</script>

<div class="search">
	<label for="ie-q">Find a supply zone or local authority</label>
	<input id="ie-q" type="search" bind:value={q} onfocus={load} oninput={load} placeholder="e.g. Carlow Town, Ballymore, Kerry" autocomplete="off" />
	{#if failed}<p class="note">The search list could not be loaded.</p>{/if}
	{#if hits.length}
		<ul>
			{#each hits as i (i.kind + i.id)}
				<li><a href={href(i)}><b>{i.name}</b> <span class="meta">{i.kind === 'zone' ? `supply zone · ${i.sub}` : 'local authority area'}</span></a></li>
			{/each}
		</ul>
	{:else if q.trim().length >= 2 && items}
		<p class="note">No match. Zone names are Uisce Éireann’s own, which are often the town or the treatment plant.</p>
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
