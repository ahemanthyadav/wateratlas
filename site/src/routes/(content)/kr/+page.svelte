<script lang="ts">
	import MapLink from '$lib/components/MapLink.svelte';
	import StatusChip from '$lib/components/StatusChip.svelte';
	import StatusIcon from '$lib/components/StatusIcon.svelte';
	import { dataUrl } from '$lib/data';
	import { longDate, monthYear, num } from '$lib/format';
	import { KR_TITLE, LINKS, type KrStatus } from '$lib/intl/kr';
	import KrOutletNote from '$lib/intl/kr/KrOutletNote.svelte';
	import KrSearch from '$lib/intl/kr/KrSearch.svelte';

	let { data } = $props();
	const m = $derived(data.kr);
	const c = $derived(m.counts);
	const levels: KrStatus[] = ['act', 'watch', 'ok', 'unknown'];
	let province = $state('');
	const provinces = $derived([...new Set(m.areas.map((a) => a.province))].sort());
	const areas = $derived(m.areas.filter((a) => !province || a.province === province));
</script>

<svelte:head>
	<title>South Korea: drinking-water tests at treatment plants · Water Atlas</title>
	<meta name="description" content="Legally required monthly tests at {num(c.plants)} South Korean water treatment plants, from K-water: lead, arsenic, nitrate, E. coli and more, by city and county. Measured at the plant, not the tap." />
</svelte:head>

<p class="crumbs"><a href="/international">Countries</a> › South Korea</p>
<p class="eyebrow">South Korea · <span lang="ko">대한민국</span></p>
<h1>Drinking water in South Korea, treatment plant by treatment plant</h1>
<MapLink region="kr" />

<KrOutletNote />

<h2>What this covers</h2>
<p>
	A report for each of the {num(c.plants)} water treatment plants (<span lang="ko">정수장</span>) in K-water’s yearly file
	of legally required drinking-water tests, from {monthYear(m.file_start)} to {monthYear(m.data_through)}. Each plant is
	tested every month for about 60 parameters set by Korean law: E. coli and other bacteria, lead, arsenic, nitrate,
	fluoride, uranium (at groundwater-fed plants), other metals, pesticides, solvents, residual chlorine, disinfection
	by-products, and taste and appearance. Each report shows the latest result, its date and the legal limit.
</p>
<p>
	The plants are run by {num(c.suppliers - 1)} local governments and by K-water, the national water corporation. Plants
	are grouped by the city or county (<span lang="ko">시·군</span>) whose government runs them; Seoul, the other
	metropolitan cities and Jeju each run their plants as one supplier and are one area. K-water’s {num(c.kwater_plants)}
	multi-regional plants sell water to several local governments; they are listed under the city or county where the
	plant stands, when the file says where that is.
</p>

<h2>What it does not cover</h2>
<ul>
	<li><b>Your tap.</b> Results are for treated water leaving the plant. Lead, copper and other problems that start in pipes, building tanks or taps do not show up.</li>
	<li><b>Your address.</b> There is no open map of which streets each plant supplies, and many towns get water from more than one plant, including K-water plants listed elsewhere.</li>
	<li><b>Every plant in Korea.</b> Only the plants in K-water’s file are here. Some cities and counties have no plant in it; their water may come from a K-water or neighbouring plant, or the file may simply not include them.</li>
	<li><b>The latest months.</b> K-water publishes the file once a year. This one ends in {monthYear(m.data_through)}.</li>
	<li><b>PFAS.</b> Korea has no legal limit for PFAS in drinking water, and they are not in the file.</li>
	<li><b>Legal violations or orders.</b> No open register of them was found; the reports rest on test results. A result over a limit is a finding, not a legal violation.</li>
</ul>

<h2>How the bottom line is decided</h2>
<ul class="levels">
	{#each levels as l (l)}<li><StatusIcon tone={l} size={18} /><b>{KR_TITLE[l]}</b></li>{/each}
</ul>
<p>{m.status_rule}</p>
<p class="note">
	Limits are those of the <a href={LINKS.law} target="_blank" rel="noopener" lang="ko">먹는물 수질기준 및 검사 등에 관한 규칙</a>
	(rules on drinking-water quality standards and testing), table 1, using the tap-water value where the rules give
	several. A value of 0 is what the file reports; it usually means the substance was below what the laboratory could
	measure, and the file does not give detection limits. For what a result means for health, see the Ministry of Climate,
	Energy and Environment’s national waterworks information system, <a href={LINKS.waternow} target="_blank" rel="noopener">waternow.go.kr</a>
	(in Korean). The US contaminant pages on this site describe US rules and do not apply here.
</p>

<h2>Sources and licences</h2>
<ul>
	{#each m.sources as s (s.name)}
		<li>
			<a href={s.url} target="_blank" rel="noopener">{s.name}</a>, {s.publisher}.
			{#if s.licence_url}<a href={s.licence_url} target="_blank" rel="noopener">{s.licence}</a>{:else}{s.licence}{/if}.
			<span class="meta">{s.attribution} Retrieved {s.retrieved}.</span>
		</li>
	{/each}
</ul>
<p class="note">
	The portal lists the K-water file as free with no restriction on use; we credit K-water as the source. Our derived
	files: <a href={dataUrl('intl/kr/meta.json')}>meta.json</a>, <a href={dataUrl('intl/kr/search.json')}>search.json</a>,
	<a href={dataUrl('intl/kr/map.geojson')}>map.geojson</a> (outlines under CC BY 4.0 with the attribution above), and one
	file per plant and area. Plant names are shown in Korean with an approximate romanization; official English spellings
	can differ.
</p>

<h2>Find your city or county</h2>
<KrSearch />

<div class="tiles four">
	{#each levels as l (l)}
		<div class="tile {l}"><b>{num(c[`status_${l}`] ?? 0)}</b><span>{KR_TITLE[l].toLowerCase()}</span></div>
	{/each}
</div>
<p class="note">
	Out of {num(c.plants)} treatment plants, {num(c.results)} test results from {monthYear(m.file_start)} to
	{monthYear(m.data_through)}. {num(c.results_over ?? 0)} {c.results_over === 1 ? 'result was' : 'results were'} over a
	limit{#if m.findings?.length}: {m.findings.map((f) => `${f.en.toLowerCase()} (${f.results} at ${f.plants} ${f.plants === 1 ? 'plant' : 'plants'}, ${f.cls === 'health' ? 'health-based' : 'indicator'})`).join(', ')}{/if}.
	Plant-outlet tests rarely fail; that says the treatment works, not that every tap is fine.
</p>

<h2>All cities and counties</h2>
<label class="filter">Province
	<select bind:value={province}>
		<option value="">All provinces</option>
		{#each provinces as p (p)}<option value={p}>{p}</option>{/each}
	</select>
</label>
<table class="areas">
	<thead>
		<tr><th>City / county</th><th class="n">Plants</th><th class="n" title={KR_TITLE.act}><StatusIcon tone="act" size={15} /></th><th class="n" title={KR_TITLE.watch}><StatusIcon tone="watch" size={15} /></th><th class="n" title={KR_TITLE.ok}><StatusIcon tone="ok" size={15} /></th><th class="n" title={KR_TITLE.unknown}><StatusIcon tone="unknown" size={15} /></th></tr>
	</thead>
	<tbody>
		{#each areas as a (a.id)}
			<tr>
				<td><a href="/kr/area/{a.id}">{a.en}</a> <span lang="ko" class="meta">{a.ko}</span> <span class="meta">{a.whole ? '' : a.province}</span></td>
				<td class="n">{a.n}{#if a.kwater}<span class="meta" title="of which K-water"> ({a.kwater} K)</span>{/if}</td><td class="n">{a.act || ''}</td><td class="n">{a.watch || ''}</td><td class="n">{a.ok || ''}</td><td class="n">{a.unknown || ''}</td>
			</tr>
		{/each}
	</tbody>
</table>
<p class="note">“K”: K-water plants standing in the area. Counts are of plants, not a ranking of places.</p>

{#if m.unplaced?.length}
	<h2>K-water plants with no location in the file</h2>
	<p class="note">The file does not say where these multi-regional plants stand, so they are on no city or county page or on the map.</p>
	<ul class="plain">
		{#each m.unplaced as p (p.id)}
			<li><a href="/kr/plant/{p.id}">{p.en} <span lang="ko">{p.name}</span></a> <StatusChip status={p.status} /></li>
		{/each}
	</ul>
{/if}

<p class="note" style="margin-top:22px">Built {longDate(m.built)} from K-water’s file updated on data.go.kr. <a href={LINKS.dataset} target="_blank" rel="noopener">Dataset page</a> · <a href="/corrections">Report an error</a></p>

<style>
	.levels { list-style: none; padding: 0; display: flex; flex-wrap: wrap; gap: 6px 18px; margin: 6px 0; }
	.levels li { display: flex; align-items: center; gap: 6px; margin: 0 !important; }
	.tiles.four { grid-template-columns: repeat(4, 1fr); }
	@media (max-width: 560px) { .tiles.four { grid-template-columns: 1fr 1fr; } }
	.tile.unknown b { color: var(--unknown); }
	.areas { width: 100%; border-collapse: collapse; font-size: 14px; }
	.areas td, .areas th { padding: 5px 6px; border-bottom: 1px solid var(--line); text-align: left; }
	.areas .n { text-align: right; width: 3.5em; white-space: nowrap; }
	.areas th.n :global(svg) { display: inline-block; }
	.filter { display: inline-flex; gap: 8px; align-items: center; font-size: 14px; margin-bottom: 8px; }
	.plain { list-style: none; padding: 0; }
	.plain li { display: flex; gap: 10px; align-items: center; margin: 4px 0; }
</style>
