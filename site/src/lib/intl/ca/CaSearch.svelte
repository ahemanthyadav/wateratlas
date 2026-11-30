<script lang="ts">
	import { getJson } from '$lib/data';
	import type { CaSearchItem } from '$lib/intl/ca';
	import PostcodeHits from '$lib/intl/PostcodeHits.svelte';

	// Local search: the list is downloaded once and filtered here.
	// Nothing typed in the box leaves the browser.
	let q = $state('');
	let items = $state<CaSearchItem[] | null>(null);
	let failed = $state(false);
	let matched = $state(false);

	const fold = (s: string) => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[-'’.]/g, ' ').replace(/\s+/g, ' ');

	let index: { item: CaSearchItem; key: string }[] = [];
	async function load() {
		if (items || failed) return;
		try {
			items = await getJson<CaSearchItem[]>(fetch, 'intl/ca/search.json', 'search index');
			index = items.map((item) => ({ item, key: fold(item.name) + ' ' + item.id }));
		} catch {
			failed = true;
		}
	}

	const hits = $derived.by(() => {
		const t = fold(q.trim());
		if (!items || t.length < 2) return [];
		const starts: CaSearchItem[] = [];
		const has: CaSearchItem[] = [];
		for (const { item, key } of index) {
			if (key.startsWith(t) || item.id === q.trim()) starts.push(item);
			else if (key.includes(t)) has.push(item);
			if (starts.length >= 12) break;
		}
		return [...starts, ...has].slice(0, 12);
	});
	const href = (i: CaSearchItem) => (i.kind === 'municipality' ? `/ca/municipality/${i.id}` : `/ca/system/${i.id}`);
</script>

<div class="search">
	<label for="ca-q">Find an Ontario municipality, drinking-water system or postal code</label>
	<input id="ca-q" type="search" bind:value={q} onfocus={load} oninput={load} autocomplete="off"
		placeholder="Municipality, system, or postal code, e.g. Ottawa, 220003154 or K1A 0B1" />
	{#if failed}<p class="note">The search list could not be loaded.</p>{/if}
	<PostcodeHits cc="ca" {q} bind:matched />
	{#if hits.length}
		<ul>
			{#each hits as h (h.kind + h.id)}
				<li><a href={href(h)}><b>{h.name}</b> <span class="meta">{h.kind === 'system' ? 'drinking-water system' : 'municipality'}{h.sub ? ` · ${h.sub}` : ''}</span></a></li>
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
