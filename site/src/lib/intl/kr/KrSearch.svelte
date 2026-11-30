<script lang="ts">
	// Local search: filters search.json in the browser. Nothing typed here is sent anywhere.
	import { dataUrl } from '$lib/data';
	import type { KrSearchItem } from '$lib/intl/kr';
	import PostcodeHits from '$lib/intl/PostcodeHits.svelte';

	let q = $state('');
	let items: KrSearchItem[] | null = $state(null);
	let failed = $state(false);
	let matched = $state(false);

	async function load() {
		if (items || failed) return;
		try {
			const r = await fetch(dataUrl('intl/kr/search.json'));
			items = r.ok ? ((await r.json()) as KrSearchItem[]) : null;
			failed = !r.ok;
		} catch {
			failed = true;
		}
	}

	// English (romanized) and Korean names both match; "-gun", "County", "시", "군" are ignored.
	const norm = (s: string): string =>
		s.toLowerCase()
			.normalize('NFD').replace(/[\u0300-\u036f]/g, '').normalize('NFC')
			.replace(/[^a-z0-9가-힣 ]+/g, ' ')
			.replace(/\b(county|city|gun|si|gu)\b/g, ' ')
			.replace(/\s+/g, ' ').trim();

	const hits = $derived.by(() => {
		const n = norm(q);
		if (!items || n.length < 1 || (n.length < 2 && !/[가-힣]/.test(n))) return [];
		const words = n.split(' ');
		const scored: [number, KrSearchItem][] = [];
		for (const it of items) {
			const name = norm(it.name);
			const ko = it.ko ?? '';
			const hay = `${name} ${ko} ${norm(it.sub ?? '')}`;
			if (!words.every((w) => hay.includes(w))) continue;
			const score = (name.startsWith(n) || ko.startsWith(n) ? 0 : 2) + (it.kind === 'area' ? 0 : 1);
			scored.push([score, it]);
		}
		return scored.sort((a, b) => a[0] - b[0]).slice(0, 12).map((s) => s[1]);
	});
	const href = (it: KrSearchItem) => (it.kind === 'area' ? `/kr/area/${it.id}` : `/kr/plant/${it.id}`);
</script>

<div class="search">
	<label for="kr-q">Find a city, county, treatment plant or postcode</label>
	<input id="kr-q" type="search" bind:value={q} onfocus={load} oninput={load} placeholder="e.g. Seoul, Jeongseon, 강릉, Guui, 03187" autocomplete="off" />
	{#if failed}<p class="note">The search list could not be loaded. Use the list of areas below.</p>{/if}
	<PostcodeHits cc="kr" {q} bind:matched />
	{#if hits.length}
		<ul>
			{#each hits as it (it.kind + it.id)}
				<li>
					<a href={href(it)}>
						<b>{it.name}</b> {#if it.ko}<span lang="ko">{it.ko}</span>{/if}
						<span class="meta">{it.kind === 'area' ? 'City / county' : 'Treatment plant'}{it.sub ? ` · ${it.sub}` : ''}</span>
					</a>
				</li>
			{/each}
		</ul>
	{:else if q.length >= 1 && items && norm(q).length >= 1 && !matched}
		<p class="note">Nothing matches “{q}”. Only places with a plant in the K-water file are listed.</p>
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
