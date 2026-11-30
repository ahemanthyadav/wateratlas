<script lang="ts">
	import { getJson } from '$lib/data';
	import type { UySearchItem } from '$lib/intl/uy';

	// Local search: the list is downloaded once and filtered here.
	// Nothing typed in the box leaves the browser.
	let q = $state('');
	let items = $state<UySearchItem[] | null>(null);
	let failed = $state(false);

	const fold = (s: string) => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[-'’]/g, ' ');

	let index: { item: UySearchItem; key: string }[] = [];
	async function load() {
		if (items || failed) return;
		try {
			items = await getJson<UySearchItem[]>(fetch, 'intl/uy/search.json', 'search index');
			index = items.map((item) => ({ item, key: fold(`${item.name} ${item.sub ?? ''}`) }));
		} catch {
			failed = true;
		}
	}

	const hits = $derived.by(() => {
		const t = fold(q.trim());
		if (!items || t.length < 2) return [];
		const starts: UySearchItem[] = [];
		const has: UySearchItem[] = [];
		for (const { item, key } of index) {
			if (key.startsWith(t)) starts.push(item);
			else if (key.includes(t)) has.push(item);
		}
		return [...starts, ...has].slice(0, 12);
	});
</script>

<div class="search">
	<label for="uy-q">Find a town or department</label>
	<input id="uy-q" type="search" bind:value={q} onfocus={load} oninput={load} autocomplete="off"
		placeholder="Town or department, e.g. Salto or Canelones" />
	{#if failed}<p class="note">The search list could not be loaded.</p>{/if}
	{#if hits.length}
		<ul>
			{#each hits as h (h.id)}
				<li><a href="/uy/town/{h.id}"><b>{h.name}</b> <span class="meta">{h.sub ?? ''}</span></a></li>
			{/each}
		</ul>
	{:else if items && q.trim().length >= 2}
		<p class="note">No match. OSE’s file covers only towns of 10,000 people or more; smaller towns are not in it.</p>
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
