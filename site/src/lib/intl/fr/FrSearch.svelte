<script lang="ts">
	import { getJson } from '$lib/data';
	import type { FrSearchItem } from '$lib/intl/fr';
	import PostcodeHits from '$lib/intl/PostcodeHits.svelte';

	// Local search: the list is downloaded once and filtered here.
	// Nothing typed in the box leaves the browser.
	let q = $state('');
	let items = $state<FrSearchItem[] | null>(null);
	let failed = $state(false);
	let matched = $state(false);

	const fold = (s: string) => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[-'’]/g, ' ');

	let index: { item: FrSearchItem; key: string }[] = [];
	async function load() {
		if (items || failed) return;
		try {
			items = await getJson<FrSearchItem[]>(fetch, 'intl/fr/search.json', 'search index');
			index = items.map((item) => ({ item, key: fold(item.name) + ' ' + item.id }));
		} catch {
			failed = true;
		}
	}

	const hits = $derived.by(() => {
		const t = fold(q.trim());
		if (!items || t.length < 2) return [];
		const starts: FrSearchItem[] = [];
		const has: FrSearchItem[] = [];
		for (const { item, key } of index) {
			if (key.startsWith(t) || item.id === q.trim()) starts.push(item);
			else if (key.includes(t)) has.push(item);
			if (starts.length >= 12) break;
		}
		return [...starts, ...has].slice(0, 12);
	});
	const href = (i: FrSearchItem) => (i.kind === 'commune' ? `/fr/commune/${i.id}` : `/fr/zone/${i.id}`);
</script>

<div class="search">
	<label for="fr-q">Find a commune, supply zone or postcode</label>
	<input id="fr-q" type="search" bind:value={q} onfocus={load} oninput={load} autocomplete="off"
		placeholder="Commune, INSEE code or code postal, e.g. Lyon or 69003" />
	{#if failed}<p class="note">The search list could not be loaded.</p>{/if}
	<PostcodeHits cc="fr" {q} bind:matched />
	{#if hits.length}
		<ul>
			{#each hits as h (h.kind + h.id)}
				<li><a href={href(h)}><b>{h.name}</b> <span class="meta">{h.kind === 'zone' ? 'supply zone' : 'commune'}{h.sub ? ` · ${h.sub}` : ''}</span></a></li>
			{/each}
		</ul>
	{:else if items && q.trim().length >= 2 && !matched}
		<p class="note">No match.</p>
	{/if}
	<p class="note">The search runs in your browser; what you type is not sent anywhere.</p>
</div>

<style>
	.search { margin: 12px 0 18px; }
	label { display: block; font-weight: 650; margin-bottom: 6px; }
	input { width: 100%; font: inherit; padding: 10px 12px; border: 1px solid var(--line); border-radius: var(--radius); background: var(--surface); }
	ul { list-style: none; padding: 0; margin: 6px 0 0; border: 1px solid var(--line); border-radius: var(--radius); background: var(--surface); }
	li { margin: 0 !important; border-top: 1px solid var(--line); }
	li:first-child { border-top: 0; }
	a { display: block; padding: 8px 12px; text-decoration: none; }
	a:hover { background: var(--info-bg); }
</style>
