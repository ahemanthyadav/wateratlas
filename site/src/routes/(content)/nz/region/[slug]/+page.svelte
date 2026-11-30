<script lang="ts">
	import { dataUrl } from '$lib/data';
	import { num } from '$lib/format';
	import { NZ_SHORT, NZ_TITLE, type NzStatus } from '$lib/intl/nz';
	import NzChip from '$lib/intl/nz/NzChip.svelte';

	let { data } = $props();
	const r = $derived(data.region);
	const year = $derived(data.nz.year);
	const LEVELS: NzStatus[] = ['act', 'watch', 'ok', 'unknown'];
	let filter = $state<NzStatus | 'all'>('all');
	const shown = $derived((r.list ?? []).filter((s) => filter === 'all' || s.status === filter));
</script>

<svelte:head>
	<title>{r.name}: drinking-water supplies · New Zealand · Water Atlas</title>
	<meta name="description" content="The {r.supplies} registered drinking-water supplies in {r.name}, New Zealand, with the water regulator’s {year} records for each: notices, notifications and rules compliance." />
</svelte:head>

<p class="crumbs"><a href="/international">Countries</a> › <a href="/nz">New Zealand</a> › {r.name}</p>
<p class="eyebrow">Region</p>
<h1>{r.name}</h1>
<p class="sub">{num(r.supplies)} registered drinking-water supplies · about {num(r.pop)} people reported served · records for {year}</p>

<table class="levels">
	<thead><tr><th>Bottom line</th><th class="n">Supplies</th></tr></thead>
	<tbody>
		{#each LEVELS as l (l)}
			<tr><td><NzChip status={l} />{#if NZ_TITLE[l] !== NZ_SHORT[l]} <span class="meta">{NZ_TITLE[l]}</span>{/if}</td><td class="n">{num(r[l] ?? 0)}</td></tr>
		{/each}
	</tbody>
</table>
<p class="note">Counts, not a ranking. Supplies are placed in the region the regulator records for them; a supply’s pipes may cross a regional boundary.</p>

<h2>Supplies</h2>
<p>
	<label for="nz-filter">Show</label>
	<select id="nz-filter" bind:value={filter}>
		<option value="all">all {num(r.supplies)}</option>
		{#each LEVELS as l (l)}<option value={l}>{NZ_TITLE[l].toLowerCase()} ({num(r[l] ?? 0)})</option>{/each}
	</select>
</p>
<div class="scroll">
	<table>
		<thead><tr><th>Supply</th><th>Supplier</th><th class="n">People</th><th>Bottom line</th></tr></thead>
		<tbody>
			{#each shown as s (s.id)}
				<tr>
					<td><a href="/nz/supply/{s.id}">{s.name}</a> <span class="meta">{s.id}{s.supply_type ? ` · ${s.supply_type}` : ''}</span></td>
					<td>{s.supplier}</td>
					<td class="n">{s.pop ? num(s.pop) : '–'}</td>
					<td><NzChip status={s.status} /></td>
				</tr>
			{/each}
		</tbody>
	</table>
</div>
<p class="note">
	Largest first, by the population each supplier reports. <a href="/nz#bottom-line">How the bottom line is decided</a> ·
	<a href={dataUrl(`intl/nz/region/${r.slug}.json`)}>This list as JSON</a>
</p>

<style>
	table { width: 100%; border-collapse: collapse; font-size: 14px; margin: 8px 0 12px; }
	th, td { text-align: left; vertical-align: top; padding: 6px 8px; border-bottom: 1px solid var(--line); }
	th { color: var(--muted); font-weight: 600; font-size: 13px; }
	.n { text-align: right; white-space: nowrap; }
	.levels { max-width: 420px; }
	.scroll { overflow-x: auto; }
	select { font: inherit; padding: 4px 6px; margin-left: 6px; }
</style>
