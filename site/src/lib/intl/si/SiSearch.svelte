<script lang="ts">
	import { getJson } from '$lib/data';
	import { zoneName, type SiSearchItem } from '$lib/intl/si';
	import PostcodeHits from '$lib/intl/PostcodeHits.svelte';

	// Local search: the list is downloaded once and filtered here.
	// Nothing typed in the box leaves the browser.
	let q = $state('');
	let items = $state<SiSearchItem[] | null>(null);
	let failed = $state(false);
	let matched = $state(false);

	const fold = (s: string) => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[-'’/]/g, ' ');

	let index: { item: SiSearchItem; key: string }[] = [];
	async function load() {
		if (items || failed) return;
		try {
			items = await getJson<SiSearchItem[]>(fetch, 'intl/si/search.json', 'search index');
			index = items.map((item) => ({ item, key: fold(`${item.name} ${item.sub ?? ''}`) + ' ' + item.id }));
		} catch {
			failed = true;
		}
	}

	const hits = $derived.by(() => {
		const t = fold(q.trim());
		if (!items || t.length < 2) return [];
		const starts: SiSearchItem[] = [];
		const has: SiSearchItem[] = [];
		for (const { item, key } of index) {
			if (key.startsWith(t) || item.id === q.trim()) starts.push(item);
			else if (key.includes(t)) has.push(item);
			if (starts.length >= 12) break;
		}
		return [...starts, ...has].slice(0, 12);
	});
</script>

<div class="search">
	<label for="si-q">Find a supply zone (name, operator or postcode)</label>
	<input id="si-q" type="search" bind:value={q} onfocus={load} oninput={load} autocomplete="off"
		placeholder="Zone, place, operator or poštna številka, e.g. Kranj, Komunala or 4000" />
	{#if failed}<p class="note">The search list could not be loaded.</p>{/if}
	<PostcodeHits cc="si" {q} bind:matched />
	{#if hits.length}
		<ul>
			{#each hits as h (h.id)}
				<li><a href="/si/zone/{h.id}"><b>{zoneName(h.name)}</b> <span class="meta">supply zone {h.id}{h.sub ? ` · ${h.sub}` : ''}</span></a></li>
			{/each}
		</ul>
	{:else if items && q.trim().length >= 2 && !matched}
		<p class="note">No match. Zone names are the ones in the monitoring files; try the operator or a nearby place.</p>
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
