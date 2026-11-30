<script lang="ts">
	import MapLink from '$lib/components/MapLink.svelte';
	import StatusChip from '$lib/components/StatusChip.svelte';
	import StatusIcon from '$lib/components/StatusIcon.svelte';
	import { dataUrl } from '$lib/data';
	import { longDate, num } from '$lib/format';
	import { LINKS, UY_TITLE, type UyStatus } from '$lib/intl/uy';
	import UySearch from '$lib/intl/uy/UySearch.svelte';

	let { data } = $props();
	const m = $derived(data.uy);
	const c = $derived(m.counts);
	const levels: UyStatus[] = ['act', 'watch', 'ok', 'unknown'];
	const untested = $derived(m.departments.flatMap((d) => d.towns).filter((t) => t.status === 'unknown'));
</script>

<svelte:head>
	<title>Uruguay: tap-water bacteria and appearance tests by town · Water Atlas</title>
	<meta name="description" content="OSE’s laboratory results for E. coli, coliform bacteria, turbidity, pH, colour and odour in Uruguay’s {m.counts.towns} largest towns. Bacteria and appearance only: no chemicals, lead or PFAS." />
</svelte:head>

<p class="crumbs"><a href="/international">Countries</a> › Uruguay</p>
<p class="eyebrow">Uruguay</p>
<h1>Drinking water in Uruguay, town by town: bacteria and appearance only</h1>
<MapLink region="uy" />

<p class="callout"><b>Only bacteria and appearance are covered.</b> OSE’s open data has six tests: E. coli, total coliform bacteria, turbidity, pH, colour and odour. There is nothing here on chemicals, lead or PFAS.</p>

<h2>What this covers</h2>
<p>
	Every result in the open data file of OSE (<span lang="es">Obras Sanitarias del Estado</span>), the state company that
	supplies drinking water across Uruguay, for its {num(c.towns)} towns of 10,000 people or more, in all
	{num(c.departments)} departments: {num(c.samples)} samples and {num(c.results)} results from {m.quarter_first} to
	{m.quarter_last}. Each town page shows the latest quarter’s results for the six parameters against Uruguay’s legal limits,
	and every quarter since {m.quarter_first.slice(0, 4)}.
</p>

<h2>What it does not cover</h2>
<ul>
	<li><b>Chemicals, lead and PFAS.</b> None of them is in OSE’s open data, so no page here can say anything about nitrate, arsenic, lead, pesticides, PFAS, disinfection by-products or any other substance. A town marked “no concerns on record” has been checked for bacteria only.</li>
	<li><b>Towns under 10,000 people</b> and rural supplies. OSE’s file leaves them out.</li>
	<li><b>Dates and places.</b> Results come per quarter, with no date and no sampling point (plant, network or tap), so a page cannot say where in town a sample was taken or whether a positive sample was followed by a clear one the same quarter.</li>
	<li><b>Legal violations and official advice.</b> Uruguay publishes no open register of them. Everything here is a test result from OSE’s own laboratories, which run the supply; it is not an independent check.</li>
	<li><b>Recent months.</b> OSE updates the file once a year; the latest results are from {m.quarter_last}.</li>
	{#if untested.length}<li><b>Bacteria in {untested.map((t) => t.name).join(', ')}.</b> OSE’s file has turbidity, pH, colour and odour for {untested.length === 1 ? 'this town' : 'these towns'} but no E. coli result since {m.quarter_recent}.</li>{/if}
</ul>

<h2>How the bottom line is decided</h2>
<ul class="levels">
	{#each levels as l (l)}<li><StatusIcon tone={l} size={18} /><b>{UY_TITLE[l]}</b></li>{/each}
</ul>
<p>{m.status_rule}</p>
<p>Limits are those of Uruguay’s drinking-water standard: the <span lang="es">Reglamento Bromatológico Nacional</span>,
	chapter 25, as replaced by <a href={m.standard.url} target="_blank" rel="noopener">Decreto 375/011</a>, which adopts
	<a href={m.standard.annex_url} target="_blank" rel="noopener">Norma UNIT 833:2008</a> (corrected reprint, July 2010). OSE’s
	file has no limit column, so Water Atlas compares each result with these values:</p>
<div class="scroll">
	<table class="lims">
		<thead><tr><th>Parameter</th><th>Legal limit</th><th>As written</th><th>Where</th></tr></thead>
		<tbody>
			{#each m.params as p (p.param)}
				<tr><td>{p.label} <span class="meta" lang="es">{p.label_es}</span></td><td>{p.lim}</td><td lang="es">{p.lim_es}</td><td class="meta">{p.lim_source}</td></tr>
			{/each}
		</tbody>
	</table>
</div>
<p class="note">
	UNIT 833 sets 1.0 NTU for turbidity as water leaves the treatment plant; Decreto 375/011 sets 3.0 NTU for water distributed
	through networks. OSE’s file does not say where each sample was taken, so turbidity is compared with 3.0 NTU. For what a
	result means for health, see OSE’s <a href={LINKS.oseQuality} target="_blank" rel="noopener" lang="es">water-quality
	observatory</a> and the <a href={LINKS.msp} target="_blank" rel="noopener">Ministry of Public Health (MSP)</a>. The US
	contaminant pages on this site describe US rules and do not apply here.
</p>

<h2>Sources and licences</h2>
<ul>
	{#each m.sources as s (s.name)}
		<li>
			<a href={s.url} target="_blank" rel="noopener">{s.name}</a>, {s.publisher}.
			Licence: <a href={s.licence_url} target="_blank" rel="noopener">{s.licence}</a>. Retrieved {longDate(s.retrieved)}.
			<br /><span class="meta">Attribution: {s.attribution}</span>
		</li>
	{/each}
</ul>
<p class="note">
	The licence allows reuse, including commercial reuse and adaptation, provided the provider, the licence and the dataset
	are named and changes are stated. The summaries on these pages are derived from OSE’s file by Water Atlas and are not
	endorsed by OSE. Our derived files: <a href={dataUrl('intl/uy/meta.json')}>meta.json</a>,
	<a href={dataUrl('intl/uy/search.json')}>search.json</a>, <a href={dataUrl('intl/uy/map.geojson')}>map.geojson</a> and one
	file per town. Report errors on the <a href="/corrections">corrections page</a>.
</p>

<UySearch />

<h2>Towns by bottom line</h2>
<div class="tiles four">
	{#each levels as l (l)}
		<div class="tile {l}"><b>{num(c[`status_${l}`] ?? 0)}</b><span>{UY_TITLE[l].toLowerCase()}</span></div>
	{/each}
</div>
<p class="note">Out of {num(c.towns)} towns. Counts of towns, not of people; larger towns have more samples, so more chances for a positive one. This is not a ranking.</p>

<h2>All towns, by department</h2>
<div class="depts">
	{#each m.departments as d (d.name)}
		<section>
			<h3>{d.name}</h3>
			<ul>
				{#each d.towns as t (t.id)}
					<li><a href="/uy/town/{t.id}">{t.name}</a> <StatusChip status={t.status} /></li>
				{/each}
			</ul>
		</section>
	{/each}
</div>

<style>
	.callout { margin: 6px 0 14px; }
	.levels { list-style: none; padding: 0; display: flex; flex-wrap: wrap; gap: 6px 18px; margin: 6px 0; }
	.levels li { display: flex; align-items: center; gap: 6px; margin: 0 !important; }
	.tiles.four { grid-template-columns: repeat(4, 1fr); }
	@media (max-width: 560px) { .tiles.four { grid-template-columns: 1fr 1fr; } }
	.tile.unknown b { color: var(--unknown); }
	.scroll { overflow-x: auto; }
	.lims { font-size: 13.5px; }
	.depts { display: grid; grid-template-columns: repeat(auto-fill, minmax(230px, 1fr)); gap: 4px 18px; }
	.depts h3 { font-size: 15px; margin: 12px 0 4px; }
	.depts ul { list-style: none; padding: 0; margin: 0; }
	.depts li { display: flex; justify-content: space-between; align-items: center; gap: 8px; margin: 0 0 4px !important; font-size: 14px; }
</style>
