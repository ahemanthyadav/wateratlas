<script lang="ts">
	import { live } from '$lib/intl/countries';
	const countries = live().map((c) => ({ href: `/${c.cc}`, name: c.name, what: c.what }));
</script>

<svelte:head>
	<title>Other countries · Water Atlas</title>
	<meta name="description" content="Which countries outside the US publish drinking-water data good enough for a Water Atlas report, and what India and Europe make public." />
</svelte:head>

<h1>Beyond the United States</h1>
<p>
	Water Atlas began with the US, where the EPA publishes a register of every public water system, a record of legal
	violations, test results and service-area maps. We checked what India and the countries of Europe publish, to see
	where the same kind of report is possible. The research was done in November 2026.
</p>

<h2>Countries on the site</h2>
<ul class="cards">
	{#each countries as c (c.href)}
		<li><a href={c.href}><b>{c.name}</b><span>{c.what}</span></a><a class="onmap" href="/map#{c.href.slice(1)}">On the map →</a></li>
	{/each}
</ul>

<h2>The main difference: test results, not violations</h2>
<p>
	No country we looked at outside the US publishes a record of legal violations against its water suppliers. Europe
	records whether each <em>sample</em> met the legal limit; India’s national standard (IS 10500) is not legally binding
	on suppliers at all. So outside the US the bottom line rests on test results:
</p>
<ul>
	<li><b>Needs attention</b>: a recent sample of a health-related substance failed its legal limit and no passing sample has followed, or the regulator lists the supply as needing corrective action.</li>
	<li><b>Worth knowing</b>: an older failure, or a failure of a quality indicator that is not a health limit.</li>
	<li><b>No concerns on record</b>: tested recently, and every health-related result met its limit.</li>
	<li><b>No recent tests</b>: nothing to go on. This is never shown as “no concerns”.</li>
</ul>
<p>Each country page explains its exact rule. A failed test is a finding, not a legal violation, and one failed tap sample — lead especially — can say more about one building’s pipes than about the supplier.</p>

<h2>Europe</h2>
<p>
	The EU’s 2020 Drinking Water Directive makes every supplier put its latest test results online, but on its own
	website, in its own format. The only EU-wide dataset lists exceedances and incidents, not every zone, and had not been
	published for download as of November 2026. A European Water Atlas has to be built one country at a time.
</p>
<table>
	<thead><tr><th>Country</th><th>What is open</th><th>Verdict</th></tr></thead>
	<tbody>
		<tr><td>France</td><td>Every official sample since 2016, monthly, with a pass/fail verdict per sample (Licence Ouverte 2.0)</td><td>On the site</td></tr>
		<tr><td>Ireland</td><td>All regulatory results yearly; the Remedial Action List twice a year; supply zones with population</td><td>On the site</td></tr>
		<tr><td>Denmark</td><td>Daily results per waterworks (CC BY 4.0), but no supply areas</td><td>On the site</td></tr>
		<tr><td>Spain</td><td>Yearly sample files, about a year late; licence unconfirmed</td><td>Possible later</td></tr>
		<tr><td>Norway</td><td>A register of supply systems with yearly results; download links were broken when checked</td><td>Possible later</td></tr>
		<tr><td>Belgium (Wallonia, Flanders)</td><td>Open supply-zone maps, but only yearly medians</td><td>Partial</td></tr>
		<tr><td>United Kingdom</td><td>Northern Ireland: open results and a postcode lookup. England and Wales: results by census area, not supply zone. Scotland: PDFs</td><td>Partial</td></tr>
		<tr><td>Italy</td><td>A national platform is designed to be public but is not live yet</td><td>Check again in 2027</td></tr>
		<tr><td>Netherlands, Portugal, Austria, Switzerland, Poland</td><td>Yearly summaries or PDFs only</td><td>Not enough</td></tr>
		<tr><td>Germany, Sweden</td><td>No national dataset</td><td>Not possible</td></tr>
		<tr><td>Finland, Czechia</td><td>Data exists but is closed by law or policy</td><td>Not possible</td></tr>
	</tbody>
</table>

<h2>India</h2>
<p>
	India tests millions of rural water samples a year under the Jal Jeevan Mission, and shows the results village by
	village on government dashboards. But there is no bulk download, no reuse licence, and the figures are reported by
	the states themselves: one state reports 18% of samples contaminated, another almost none, which points to
	differences in testing and reporting rather than in water. Government auditors have questioned the tap-connection
	figures too. There is also no public map of which water scheme serves which area; one is being built.
</p>
<p>
	What India does publish openly is groundwater chemistry from about 15,000 monitoring wells a year (Central Ground
	Water Board). That describes aquifers, not taps, so the India section is a <a href="/in">district map of groundwater
	quality</a>: useful context on arsenic, fluoride, nitrate and uranium, not a verdict on anyone’s water.
</p>

<h2>Licences</h2>
<p>
	Each country’s data keeps its own licence, listed on that country’s page and on <a href="/data">Download the data</a>.
	The Water Atlas licence (CC BY 4.0) covers only what we derive, and only where the source allows it.
</p>

<style>
	.cards { list-style: none; padding: 0; display: grid; grid-template-columns: repeat(auto-fill, minmax(220px, 1fr)); gap: 10px; }
	.cards a { display: flex; flex-direction: column; gap: 4px; padding: 12px 14px; border: 1px solid var(--line); border-radius: var(--radius); background: var(--surface); color: var(--ink); text-decoration: none; height: 100%; }
	.cards a:hover { border-color: var(--accent); }
	.cards span { color: var(--muted); font-size: 14px; }
	.cards li { display: flex; flex-direction: column; }
	.cards li > a:first-child { flex: 1; border-bottom-left-radius: 0; border-bottom-right-radius: 0; }
	.cards .onmap { padding: 7px 14px; border: 1px solid var(--line); border-top: 0; border-radius: 0 0 var(--radius) var(--radius); font-size: 13.5px; font-weight: 600; background: var(--surface); }
	table { width: 100%; border-collapse: collapse; font-size: 14px; margin: 8px 0 16px; }
	th, td { text-align: left; vertical-align: top; padding: 7px 8px; border-bottom: 1px solid var(--line); }
	th { color: var(--muted); font-weight: 600; }
</style>
