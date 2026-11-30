<script lang="ts">
	import { untrack } from 'svelte';
	import { num } from '$lib/format';
	import { LAYERS, NODATA } from '$lib/layers';
	import { page } from '$app/state';
	import { ui } from '$lib/ui.svelte';
	import { byCode } from '$lib/intl/countries';
	import { type Region, IE_LABELS, IE_RAMP, IN_KEYS, REGIONS, SOME_ACT_COLOR, STATUS_COLOR } from '$lib/intl/regions';
	import { RAMP_LABELS as IN_LABELS, RAMP as IN_RAMP } from '$lib/intl/in';
	let { data } = $props();
	const STATUS_LEGEND = [
		[STATUS_COLOR.act, 'Needs attention'], [STATUS_COLOR.watch, 'Worth knowing'],
		[STATUS_COLOR.ok, 'No concerns on record'], [STATUS_COLOR.unknown, 'No recent tests']
	];

	$effect(() => untrack(() => ui.showHome()));

	// /map#fr opens the map on France; switching country updates the address, so it can be shared.
	$effect(() => {
		const h = page.url.hash.slice(1);
		if (REGIONS.some((r) => r.id === h)) untrack(() => { if (ui.region !== h) ui.region = h as Region; });
	});
	$effect(() => {
		// The browser's own call: SvelteKit's replaceState fails while the page is still
		// starting up, and a hash-only change needs no router involvement.
		const r = ui.region;
		if (location.hash !== `#${r}`) history.replaceState(history.state, '', `#${r}`);
	});
	const layer = $derived(LAYERS.find((l) => l.id === ui.layerId) ?? LAYERS[0]);
	const n = $derived(data.meta.national);
	const since = $derived(data.meta.recent_since.slice(0, 4));
</script>

<svelte:head>
	<title>Drinking water map of every US county · Water Atlas</title>
	<meta name="description" content="Map of drinking water violations, PFAS, lead, water sources and private wells for every county in the United States." />
</svelte:head>

<div class="regions" role="radiogroup" aria-label="Country">
	{#each REGIONS as r (r.id)}
		<label class:on={r.id === ui.region}><input type="radio" name="region" value={r.id} bind:group={ui.region} />{r.name}</label>
	{/each}
</div>

{#if ui.region === 'us'}
<h1>Drinking water, county by county</h1>
<p class="sub">Click a county for its utilities, or search for an address above.</p>

<h2 id="colour" class="eyebrow" style="margin-top:20px">Colour the map by</h2>
<div class="layers" role="radiogroup" aria-labelledby="colour">
	{#each LAYERS as l (l.id)}
		<label class:on={l.id === ui.layerId}>
			<input type="radio" name="layer" value={l.id} bind:group={ui.layerId} />{l.name}
		</label>
	{/each}
</div>
<div class="legend">
	{#each layer.colors as c, i (i)}<div><i style:background={c}></i>{layer.labels[i]}</div>{/each}
	<div><i style:background={NODATA}></i>{layer.nodata ?? 'No data'}</div>
</div>
<p class="note">{layer.note}</p>

<h2 class="eyebrow" style="margin-top:24px">The country at a glance</h2>
<div class="tiles">
	<div class="tile"><b>{num(n.cws)}</b><span>community water systems</span></div>
	<div class="tile act"><b>{num(n.cws_act)}</b><span>need attention now</span></div>
	<div class="tile watch"><b>{num(n.cws_mcl5)}</b><span>exceeded a contaminant limit since {since}</span></div>
	<div class="tile"><b>{num(n.pfas_over)}</b><span>of {num(n.pfas_tested)} tested had PFOA/PFOS above 4 ppt</span></div>
</div>
<p class="note">
	<a href="/changes">{num(n.new_hb_violations)} new health-based violations</a> were reported in the latest EPA update.
	Prefer tables? <a href="/states">Browse by state</a>.
</p>
<p class="note">
	Data through {data.meta.sdwis_asof}. This site reports public records; it is not health advice.
	<a href="/about">Sources and method</a>.
</p>
{:else}
	{@const name = REGIONS.find((r) => r.id === ui.region)?.name}
	<h1>{name}</h1>
	{#if ui.region === 'fr'}
		<p>Each commune is coloured by the status of the supply zones that serve it: dark red when all of them need attention, light red when only some do, otherwise the most serious status among them. A large town has several zones, and the water differs between them; the commune page lists each one. Supply-zone outlines are not openly licensed, so the map shows communes.</p>
	{:else if ui.region === 'ie'}
		<p>Each local authority area is coloured by the <b>share of people on public supplies whose supply zone needs attention</b>. Supply-zone outlines are not published, so the map cannot show zones; click an area for its zones.</p>
	{:else if ui.region === 'dk'}
		<p>Each dot is a <b>waterworks</b>, where the national database places it, coloured by its status. In towns, water from several waterworks is mixed in the pipes, so the nearest dot is not necessarily your water.</p>
	{:else if ui.region === 'in'}
		<p>Each district is coloured by the <b>share of groundwater monitoring wells above India’s drinking-water limit</b> (IS 10500). These wells measure aquifers, not anyone’s tap water. Boundaries are Survey of India’s.</p>
		<div class="regions small" role="radiogroup" aria-label="Substance">
			{#each IN_KEYS as [k, label] (k)}
				<label class:on={k === ui.inKey}><input type="radio" name="inkey" value={k} bind:group={ui.inKey} />{label}</label>
			{/each}
		</div>
	{:else}
		{@const c = byCode(ui.region)}
		<p>{c?.mapNote ?? (c && c.map !== 'custom' && c.map.kind === 'circle'
			? 'Each dot is a water supply, coloured by its status. A dot shows where the supply or its plant is recorded, not exactly where its water goes.'
			: 'Each area is coloured by the status of the water supplies in it: dark red when all of them need attention, light red when only some do, otherwise the most serious status among them.')}</p>
	{/if}
	<div class="legend">
		{#if ui.region === 'ie'}
			{#each IE_RAMP as c, i (i)}<div><i style:background={c}></i>{IE_LABELS[i]}</div>{/each}
		{:else if ui.region === 'in'}
			{#each IN_RAMP as c, i (i)}<div><i style:background={c}></i>{i === 0 ? 'No tested well above the limit' : `${IN_LABELS[i]} of tested wells above it`}</div>{/each}
			<div><i style:background={NODATA}></i>No well tested</div>
		{:else}
			{@const c = byCode(ui.region)}
			{@const grouped = ui.region === 'fr' || (c && c.map !== 'custom' && c.map.kind === 'fill')}
			{#each STATUS_LEGEND as [col, label] (label)}
				<div><i style:background={col}></i>{grouped && col === STATUS_COLOR.act ? 'Needs attention (every supply in it)' : label}{#if ui.region === 'fr' && col === STATUS_COLOR.unknown}, or no supply zone listed{/if}</div>
				{#if grouped && col === STATUS_COLOR.act}<div><i style:background={SOME_ACT_COLOR}></i>Some of its supplies need attention</div>{/if}
			{/each}
		{/if}
	</div>
	<p class="note">
		{#if ui.region === 'in'}Context only: there is no bottom line for India.{:else}Statuses rest on test results, not legal violations; each has a fourth state, “no recent tests”, that never means “no concerns”.{/if}
		Click a place for its page.
	</p>
	<p><a href="/{ui.region}">Open the {name} section →</a> · <a href="/international">About other countries</a></p>
{/if}

<style>
	.layers label { display: block; padding: 7px 9px; border: 1px solid transparent; border-radius: 6px; cursor: pointer; }
	.layers label:hover { background: #f1f0ea; }
	.layers input { margin-right: 8px; }
	.layers label.on { background: #fff; border-color: var(--line); font-weight: 600; box-shadow: var(--shadow); }
	.regions { display: flex; flex-wrap: wrap; gap: 6px; margin: 0 0 14px; }
	.regions label { padding: 6px 11px; border: 1px solid var(--border-strong); border-radius: 6px; cursor: pointer; font-size: 13.5px; background: var(--surface); }
	.regions label.on { border-color: var(--accent); background: var(--accent); color: #fff; font-weight: 650; }
	.regions input { position: absolute; opacity: 0; pointer-events: none; }
	.regions.small { margin-top: 4px; }
	.legend { margin: 12px 0 6px; display: grid; gap: 4px; font-size: 13px; }
	.legend div { display: flex; align-items: center; gap: 8px; min-height: 14px; }
	.legend i { width: 22px; height: 14px; border-radius: 3px; border: 1px solid rgba(0, 0, 0, 0.15); flex: none; }
</style>
