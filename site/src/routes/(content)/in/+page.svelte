<script lang="ts">
	import MapLink from '$lib/components/MapLink.svelte';
	import { onMount } from 'svelte';
	import { num } from '$lib/format';
	import DistrictMap from '$lib/intl/in/DistrictMap.svelte';
	import DistrictSearch from '$lib/intl/in/DistrictSearch.svelte';
	import { LINKS, NODATA, RAMP, RAMP_LABELS, SHORT, fmt, pctText, rejectLimit, type ParamKey } from '$lib/intl/in';

	let { data } = $props();
	const india = $derived(data.india);
	const mapped = $derived(india.limits.filter((l) => l.map_year));
	const absent = $derived(india.limits.filter((l) => !l.map_year));
	let key = $state<ParamKey>('fluoride');
	const limit = $derived(india.limits.find((l) => l.key === key)!);
	const list = (xs: string[]) => (xs.length < 2 ? xs.join('') : `${xs.slice(0, -1).join(', ')} and ${xs.at(-1)}`);
	const nat = (k: ParamKey, y?: number) => india.national.find((n) => n.param === k && n.year === y);

	const states = $derived.by(() => {
		const byState = new Map<string, { code: string; name: string; districts: { id: string; name: string }[] }>();
		for (const s of data.search) if (s.kind === 'state') byState.set(s.name, { code: s.id, name: s.name, districts: [] });
		for (const d of data.search) if (d.kind === 'district') byState.get(d.sub)?.districts.push({ id: d.id, name: d.name });
		for (const s of byState.values()) s.districts.sort((a, b) => a.name.localeCompare(b.name));
		return [...byState.values()].sort((a, b) => a.name.localeCompare(b.name));
	});

	// A search hit for a state links to #st-<code>: open that state's list.
	function openHash() {
		const m = location.hash.match(/^#st-(\w+)$/);
		const el = m && document.getElementById(`st-${m[1]}`);
		if (el instanceof HTMLDetailsElement) el.open = true;
	}
	onMount(() => {
		openHash();
		addEventListener('hashchange', openHash);
		return () => removeEventListener('hashchange', openHash);
	});
	const cgwb = $derived(india.sources[0]);
</script>

<svelte:head>
	<title>India: groundwater quality by district · Water Atlas</title>
	<meta name="description" content="How many Central Ground Water Board monitoring wells in each Indian district were above the IS 10500 drinking-water limits for fluoride, nitrate, uranium and salinity. Aquifer monitoring, not tap water." />
</svelte:head>

<p class="crumbs"><a href="/international">Countries</a></p>
<p class="eyebrow">India</p>
<h1>Groundwater quality by district</h1>
<MapLink region="in" />

<h2>What this covers</h2>
<p>
	Every year the Central Ground Water Board (CGWB) samples about 14,000 monitoring wells across India and tests the water
	in a laboratory. For each of {num(india.counts.districts)} districts this page shows how many of those wells were tested
	for {list(mapped.map((l) => SHORT[l.key].toLowerCase()))}, and how many were above the limit in India’s drinking-water standard,
	IS 10500. The latest data year here is {india.data_through}.
</p>

<div class="callout">
	<p><b>These are monitoring wells, not taps.</b> CGWB uses them to study the shallow groundwater beneath a district.
		Nobody’s drinking water was tested for these figures, and they say nothing certain about any household, village, or
		water scheme. Your own water may come from somewhere else entirely: a piped supply, a deeper borewell, or a river
		or reservoir.</p>
</div>

<h2>What it does not cover</h2>
<ul>
	<li>Tap water. India publishes village test results from the Jal Jeevan Mission only as dashboards without a reuse
		licence, so they are not used here. <a href={LINKS.jjmVillage} rel="external">Check your village’s results on the Jal Jeevan Mission site</a>.</li>
	<li>Bacteria. The wells are not tested for them.</li>
	{#if absent.length}
		<li>{absent.map((l) => l.name).join(' and ')}. The CGWB data files we could obtain do not include
			{absent.length === 1 ? 'it' : 'them'}, so the map shows {absent.length === 1 ? 'it' : 'them'} as not tested.
			See the <a href="#sources">sources</a>.</li>
	{/if}
	<li>Household tap connections. No district-level figures with a stated reuse licence were available.</li>
</ul>

<h2>Why there is no bottom line</h2>
<p>{india.status_rule}</p>
<p>
	A well above the limit is a test result, not a legal violation: IS 10500 is a standard, and
	<a href={LINKS.notBinding} rel="external">it is not mandatory for agencies that supply drinking water</a>. Having no
	well above the limit is not a sign that water in the district is safe.
</p>

<h2 id="sources">Sources and licences</h2>
<ul>
	{#each india.sources as s (s.name)}
		<li>
			<a href={s.url} rel="external">{s.name}</a>, {s.publisher}. {s.licence}
			(<a href={s.licence_url} rel="external">terms</a>).
		</li>
	{/each}
</ul>
{#if india.mirrored}
	<p class="note">
		cgwb.gov.in could not be reached when this was built, so
		{(cgwb.files ?? []).filter((f) => !f.official_url).map((f) => f.year).join(' and ')} data came from Internet Archive copies of
		CGWB’s own files. The numbers are CGWB’s, unchanged. Districts are matched to wells by their coordinates
		({india.counts.match_pct}% of {num(india.counts.wells)} well samples placed in a district).
	</p>
{/if}

<DistrictSearch items={data.search} />

<h2>Across India</h2>
<div class="tiles">
	{#each mapped as l (l.key)}
		{@const n = nat(l.key, l.map_year)}
		{#if n}
			<div class="tile">
				<b>{pctText(n.pct)}</b>
				<span>of {num(n.n_tested)} wells above {fmt(rejectLimit(l), l.key)} for {l.name.toLowerCase()} ({l.map_year}){n.districts_over ? `, in ${n.districts_over} districts` : ''}</span>
			</div>
		{/if}
	{/each}
</div>

<h2>Map</h2>
<div class="pick" role="radiogroup" aria-label="Substance shown on the map">
	{#each india.limits as l (l.key)}
		<button role="radio" aria-checked={key === l.key} class:on={key === l.key} disabled={!l.map_year}
			onclick={() => (key = l.key)}>{SHORT[l.key]}{l.map_year ? '' : ' (no data)'}</button>
	{/each}
</div>
<p class="note">
	Share of monitoring wells tested in {limit.map_year} that were above {fmt(rejectLimit(limit), limit.key)} for
	{limit.name.toLowerCase()} (IS 10500: {limit.permissible != null ? `acceptable ${fmt(limit.acceptable, limit.key)}, up to ${fmt(limit.permissible, limit.key)} only where there is no other source` : `${fmt(limit.acceptable, limit.key)}, no relaxation`}).
	Many districts have fewer than 20 wells, so one well can move the colour a lot. Select a district for the counts.
</p>
<DistrictMap limits={india.limits} {key} />
<ul class="legend" aria-label="Legend">
	{#each RAMP as c, i (c)}
		<li><span class="sw" style:background={c}></span>{RAMP_LABELS[i]}</li>
	{/each}
	<li><span class="sw" style:background={NODATA}></span>Not tested / no data</li>
</ul>

<h2>Districts by state</h2>
{#each states as s (s.code)}
	<details id="st-{s.code}">
		<summary>{s.name} <span class="meta">{s.districts.length} {s.districts.length === 1 ? 'district' : 'districts'}</span></summary>
		<ul class="cols">
			{#each s.districts as d (d.id)}<li><a href="/in/district/{d.id}">{d.name}</a></li>{/each}
		</ul>
	</details>
{/each}

<p class="note">
	Data: Central Ground Water Board, Ministry of Jal Shakti. District boundaries: Survey of India, via the National Water
	Data Portal. Built {india.built}.
</p>

<style>
	.pick { display: flex; flex-wrap: wrap; gap: 6px; margin: 6px 0 8px; }
	.pick button { padding: 6px 11px; border-radius: 999px; font-size: 14px; }
	.pick button.on { background: var(--accent); border-color: var(--accent); color: #fff; }
	.pick button:disabled { color: var(--muted); border-style: dashed; cursor: not-allowed; }
	.legend { list-style: none; padding: 0; margin: 10px 0 0; display: flex; flex-wrap: wrap; gap: 6px 16px; font-size: 13px; color: var(--muted); }
	.legend li { margin: 0 !important; display: flex; align-items: center; gap: 6px; }
	.sw { width: 16px; height: 12px; border-radius: 3px; border: 1px solid rgba(0, 0, 0, 0.12); display: inline-block; }
	.tiles { grid-template-columns: repeat(auto-fill, minmax(170px, 1fr)); }
	details { border-bottom: 1px solid var(--line); padding: 6px 0; }
	summary { cursor: pointer; font-weight: 600; }
	.cols { columns: 3 180px; padding-left: 18px; margin: 8px 0; font-size: 14.5px; }
	.cols li { margin-bottom: 3px; }
</style>
