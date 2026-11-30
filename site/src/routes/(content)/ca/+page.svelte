<script lang="ts">
	import MapLink from '$lib/components/MapLink.svelte';
	import StatusIcon from '$lib/components/StatusIcon.svelte';
	import { num, pct } from '$lib/format';
	import { CA_TITLE, date, LINKS, pname, type CaStatus } from '$lib/intl/ca';
	import CaSearch from '$lib/intl/ca/CaSearch.svelte';

	let { data } = $props();
	const m = $derived(data.ca);
	const c = $derived(m.counts);
	const since = $derived(m.fiscal_years[0]);
	const latest = $derived(m.fiscal_years[m.fiscal_years.length - 1]);
	const levels: CaStatus[] = ['act', 'watch', 'ok', 'unknown'];
	const count = (l: CaStatus) => c[`status_${l}`] ?? 0;
</script>

<svelte:head>
	<title>Ontario, Canada drinking water by system and municipality · Water Atlas</title>
	<meta name="description" content="Test results, adverse incidents, orders and convictions for every regulated drinking-water system in Ontario, Canada, from the provincial environment ministry’s open data." />
</svelte:head>

<p class="crumbs"><a href="/international">Countries</a> › Canada (Ontario)</p>
<p class="eyebrow">Outside the US</p>
<h1>Canada (Ontario)</h1>
<MapLink region="ca" />

<p class="callout">This section covers the province of Ontario only. Other provinces and territories are not covered yet: none publishes comparable test results as open data.</p>

<h2>What this covers</h2>
<p>
	Every regulated drinking-water system in Ontario — {num(c.systems)} systems with a test result in {latest}, from
	city networks to trailer parks, camps and care homes with their own well — and the records the provincial
	Ministry of the Environment, Conservation and Parks publishes on each: {num(c.results)} test results from fiscal
	year {since} to {latest} (Ontario’s fiscal year runs from 1 April to 31 March), each with the provincial standard and
	the ministry’s own “over the standard” flag; {num(c.awqis)} adverse water quality incidents the systems reported;
	{num(c.orders)} orders the ministry issued; {num(c.convictions)} convictions; and inspection results. Data runs to
	{date(m.data_through)}: the ministry publishes each year about eight months after it ends.
</p>
<p>
	Systems are grouped by the municipality they are in. The ministry’s test results name no place, so a system is
	placed using its other files (inspection ratings, incident reports and orders name the municipality). That works for
	{num(m.match.mun_placed)} of {num(m.match.mun)} municipal residential systems and {num(m.match.placed)} of
	{num(m.match.systems)} systems in all; the rest have a page but are not on the map.
</p>

<h2>What it does not cover</h2>
<ul>
	<li>Other provinces and territories, and First Nations reserves, whose water systems fall under federal rules.</li>
	<li>Private wells. The province’s page on <a href={LINKS.wells} target="_blank" rel="noopener">wells on your property</a> explains testing your own well.</li>
	<li>Whether the water may be drunk today. When a result is over a standard, the local public health unit decides on drinking-water advisories; those are not in this data.</li>
	<li>Exact service areas. A system is shown in the municipality where it is, which is not always every place it supplies.</li>
	<li>PFAS: the published results contain none.</li>
	<li>Lead tested in schools and child-care centres ({num(c.results_243)} results at {num(c.facilities_243)} facilities since {since}). Those samples describe each building’s own plumbing, so they are kept out of the system reports.</li>
</ul>

<h2 id="bottom-line">How the bottom line is decided</h2>
<p>{m.status_rule}</p>
<p class="note">
	Standards are Ontario’s Drinking Water Quality Standards (<a href={LINKS.standards} target="_blank" rel="noopener">O. Reg. 169/03</a>),
	as printed with each result. For what a result or an advisory means for your health, ask your
	<a href={LINKS.phu} target="_blank" rel="noopener">local public health unit</a>; the province’s
	<a href={LINKS.drinkingWater} target="_blank" rel="noopener">drinking water pages</a> and the
	<a href={LINKS.inspectorReport} target="_blank" rel="noopener">Chief Drinking Water Inspector’s annual report</a> explain how the system works.
</p>

<h2>Sources and licences</h2>
<ul>
	{#each m.sources as s (s.url)}
		<li><a href={s.url} target="_blank" rel="noopener">{s.name}</a> — {s.publisher}. Licence: <a href={s.licence_url} target="_blank" rel="noopener">{s.licence}</a>. Retrieved {date(s.retrieved)}.<br /><span class="meta">{s.attribution}</span></li>
	{/each}
</ul>
<p class="note">The summaries on these pages are derived from those files by Water Atlas and are not endorsed by the Government of Ontario. Report errors on the <a href="/corrections">corrections page</a>.</p>

<CaSearch />

<h2>Systems by bottom line</h2>
<div class="levels">
	{#each levels.filter((l) => l !== 'unknown' || count(l) > 0) as l (l)}
		<div class="lv {l}"><StatusIcon tone={l} size={22} /><div><b>{num(count(l))}</b> <span>{CA_TITLE[l]}</span><span class="meta">{pct((100 * count(l)) / c.systems)} of systems</span></div></div>
	{/each}
</div>
<p class="note">Counts of systems with a test result in {latest}, not of people: the data has no population per system.{#if c.systems_older} Another {num(c.systems_older)} systems have no result in {latest} (closed, merged or not sampled) and are left out; they keep their pages, and those with no result since {since} show “{CA_TITLE.unknown}”.{/if}
	Most common reasons for “needs attention”:
	{#each m.act_drivers as d, i (d.name)}{i ? '; ' : ' '}{pname(d.name)} ({num(d.systems)}){/each}.</p>

<div class="scroll">
	<table>
		<thead><tr><th>Kind of system</th><th class="n">Systems</th><th class="n">Needs attention</th><th class="n">Worth knowing</th><th class="n">No concerns</th><th class="n">No recent tests</th></tr></thead>
		<tbody>
			{#each m.categories as r (r.code)}
				<tr><td>{r.name} <span class="meta">({r.code})</span></td><td class="n">{num(r.systems)}</td><td class="n">{num(r.act ?? 0)}</td><td class="n">{num(r.watch ?? 0)}</td><td class="n">{num(r.ok ?? 0)}</td><td class="n">{num(r.unknown ?? 0)}</td></tr>
			{/each}
		</tbody>
	</table>
</div>
<p class="note">Kinds of system are tested at different rates and for different parameters, so these counts are not a ranking.</p>

<style>
	.levels { display: grid; grid-template-columns: repeat(auto-fill, minmax(170px, 1fr)); gap: 8px; margin: 10px 0; }
	.lv { display: flex; gap: 10px; align-items: center; border: 1px solid var(--line); border-radius: var(--radius); padding: 10px 12px; background: var(--surface); }
	.lv b { font-size: 20px; display: block; }
	.lv span { display: block; font-size: 13.5px; }
	.scroll { overflow-x: auto; }
</style>
