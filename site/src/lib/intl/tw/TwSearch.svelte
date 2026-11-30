<script lang="ts">
	import { getJson } from '$lib/data';
	import type { TwSearchItem } from '$lib/intl/tw';
	import PostcodeHits from '$lib/intl/PostcodeHits.svelte';

	// Local search: the list is downloaded once and filtered here.
	// Nothing typed in the box leaves the browser.
	let q = $state('');
	let items = $state<TwSearchItem[] | null>(null);
	let failed = $state(false);
	let matched = $state(false);

	// Case, accents and apostrophes folded; 台 and 臺 treated as the same character.
	const fold = (s: string) =>
		s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[-'’]/g, ' ').replace(/台/g, '臺');

	let index: { item: TwSearchItem; key: string }[] = [];
	async function load() {
		if (items || failed) return;
		try {
			items = await getJson<TwSearchItem[]>(fetch, 'intl/tw/search.json', 'search index');
			index = items.map((item) => ({ item, key: fold(`${item.name} ${item.sub ?? ''}`) }));
		} catch {
			failed = true;
		}
	}

	const hits = $derived.by(() => {
		const t = fold(q.trim());
		if (!items || t.length < 1 || (t.length < 2 && /^[a-z0-9 ]$/.test(t))) return [];
		const words = t.split(/\s+/).filter(Boolean);
		const starts: TwSearchItem[] = [];
		const has: TwSearchItem[] = [];
		for (const { item, key } of index) {
			if (!words.every((w) => key.includes(w))) continue;
			if (key.startsWith(words[0]) || key.includes(' ' + words[0])) starts.push(item);
			else has.push(item);
		}
		return [...starts, ...has].slice(0, 12);
	});
</script>

<div class="search">
	<label for="tw-q">Find a township or district, or enter a postal code</label>
	<input id="tw-q" type="search" bind:value={q} onfocus={load} oninput={load} autocomplete="off"
		placeholder="English or Chinese name or postal code, e.g. Da'an Taipei, 大安區 or 106" />
	{#if failed}<p class="note">The search list could not be loaded.</p>{/if}
	<PostcodeHits cc="tw" {q} bind:matched />
	{#if hits.length}
		<ul>
			{#each hits as h (h.id)}
				<li><a href="/tw/township/{h.id}"><b>{h.name}</b> <span class="meta">{h.sub}</span></a></li>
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
