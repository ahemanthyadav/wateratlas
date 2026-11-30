<script lang="ts">
	// Local search: filters search.json in the browser. Nothing typed here is sent anywhere.
	import { dataUrl } from '$lib/data';
	import type { DkSearchItem } from '$lib/intl/dk';
	import PostcodeHits from '$lib/intl/PostcodeHits.svelte';

	let q = $state('');
	let matched = $state(false);
	let items: DkSearchItem[] | null = $state(null);
	let failed = $state(false);

	async function load() {
		if (items || failed) return;
		try {
			const r = await fetch(dataUrl('intl/dk/search.json'));
			items = r.ok ? ((await r.json()) as DkSearchItem[]) : null;
			failed = !r.ok;
		} catch {
			failed = true;
		}
	}

	// "Københavns", "Kobenhavns" and "Kjøbenhavn"-style spellings all match.
	const norm = (s: string): string =>
		s.toLowerCase()
			.replace(/æ/g, 'ae').replace(/ø/g, 'o').replace(/å/g, 'a').replace(/aa/g, 'a').replace(/oe/g, 'o')
			.normalize('NFD').replace(/[\u0300-\u036f]/g, '')
			.replace(/[^a-z0-9 ]+/g, ' ').replace(/\s+/g, ' ').trim();

	const hits = $derived.by(() => {
		const n = norm(q);
		if (!items || n.length < 2) return [];
		const words = n.split(' ');
		const scored: [number, DkSearchItem][] = [];
		for (const it of items) {
			const name = norm(it.name);
			const hay = name + ' ' + norm(it.sub ?? '');
			if (!words.every((w) => hay.includes(w))) continue;
			const score = (name.startsWith(n) ? 0 : 2) + (it.kind === 'municipality' ? 0 : 1);
			scored.push([score, it]);
		}
		return scored.sort((a, b) => a[0] - b[0]).slice(0, 12).map((s) => s[1]);
	});
	const href = (it: DkSearchItem) => (it.kind === 'municipality' ? `/dk/municipality/${it.id}` : `/dk/waterworks/${it.id}`);
</script>

<div class="search">
	<label for="dk-q">Find a municipality, waterworks or postnummer</label>
	<input id="dk-q" type="search" bind:value={q} onfocus={load} oninput={load} placeholder="e.g. Aarhus, Søndersø or 8000" autocomplete="off" />
	{#if failed}<p class="note">The search list could not be loaded. Use the list of municipalities below.</p>{/if}
	<PostcodeHits cc="dk" {q} bind:matched />
	{#if hits.length}
		<ul>
			{#each hits as it (it.kind + it.id)}
				<li><a href={href(it)}><b>{it.name}</b> <span class="meta">{it.kind === 'municipality' ? 'Municipality' : 'Waterworks'}{it.sub ? ` · ${it.sub}` : ''}</span></a></li>
			{/each}
		</ul>
	{:else if q.length >= 2 && items && !matched}
		<p class="note">Nothing matches “{q}”.</p>
	{/if}
	<p class="note small">Searching happens in your browser; nothing you type is sent anywhere.</p>
</div>

<style>
	.search { margin: 12px 0 18px; }
	label { display: block; font-weight: 600; margin-bottom: 6px; }
	input { width: 100%; font-size: 16px; padding: 10px 12px; border: 1px solid var(--border-strong); border-radius: var(--radius); }
	ul { list-style: none; padding: 0; margin: 6px 0 0; border: 1px solid var(--line); border-radius: var(--radius); background: var(--surface); }
	li { margin: 0 !important; border-top: 1px solid var(--line); }
	li:first-child { border-top: none; }
	li a { display: block; padding: 8px 12px; text-decoration: none; }
	li a:hover { background: var(--info-bg); }
	.small { font-size: 12.5px; margin-top: 6px; }
</style>
