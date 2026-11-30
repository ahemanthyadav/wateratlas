<script lang="ts">
	import { getJson } from '$lib/data';
	import { sysName, type BrSearchItem } from '$lib/intl/br';

	// Local search: the list is downloaded once and filtered here.
	// Nothing typed in the box leaves the browser.
	let q = $state('');
	let items = $state<BrSearchItem[] | null>(null);
	let failed = $state(false);

	const fold = (s: string) => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[-'’]/g, ' ');

	let index: { item: BrSearchItem; key: string }[] = [];
	async function load() {
		if (items || failed) return;
		try {
			items = await getJson<BrSearchItem[]>(fetch, 'intl/br/search.json', 'search index');
			index = items.map((item) => ({ item, key: fold(item.name) + ' ' + item.id.toLowerCase() }));
		} catch {
			failed = true;
		}
	}

	const hits = $derived.by(() => {
		const raw = q.trim();
		const t = fold(raw);
		if (!items || t.length < 2) return [];
		const starts: BrSearchItem[] = [];
		const has: BrSearchItem[] = [];
		// A 6-digit SISAGUA município code also finds the 7-digit IBGE code.
		const six = /^\d{6}$/.test(raw) ? raw : null;
		for (const { item, key } of index) {
			if (key.startsWith(t) || item.id === raw.toUpperCase() || (six && item.kind === 'municipio' && item.id.startsWith(six))) starts.push(item);
			else if (key.includes(t)) has.push(item);
			if (starts.length >= 12) break;
		}
		return [...starts, ...has].slice(0, 12);
	});
	const href = (i: BrSearchItem) => (i.kind === 'municipio' ? `/br/municipio/${i.id}` : `/br/system/${i.id}`);
</script>

<div class="search">
	<label for="br-q">Find a município or water system</label>
	<input id="br-q" type="search" bind:value={q} onfocus={load} oninput={load} autocomplete="off"
		placeholder="Município name or IBGE code, e.g. Recife or 2611606" />
	{#if failed}<p class="note">The search list could not be loaded.</p>{/if}
	{#if hits.length}
		<ul>
			{#each hits as h (h.kind + h.id)}
				<li><a href={href(h)}><b>{h.kind === 'system' ? sysName(h.name) : h.name}</b> <span class="meta">{h.kind === 'system' ? 'water system' : 'município'}{h.sub ? ` · ${h.sub}` : ''}</span></a></li>
			{/each}
		</ul>
	{:else if items && q.trim().length >= 2}
		<p class="note">No match. Small alternative supplies are listed on their município’s page.</p>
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
