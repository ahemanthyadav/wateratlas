<script lang="ts">
	let { data } = $props();
	const m = $derived(data.meta);
</script>

<svelte:head>
	<title>Sources and method · Water Atlas</title>
	<meta name="description" content="Where Water Atlas data comes from, what each term means, and the limits of the data." />
</svelte:head>

<h1>Sources and method</h1>
<p>
	Everything here comes from public US government data. Nothing is measured or modelled by this site, apart from the
	population split described below. The site reports records; it is not health advice, and it does not rate or grade utilities.
</p>

<h2>How the bottom line is decided</h2>
<p>Every utility gets one of three answers. They rest only on recorded findings, never on a model or a score:</p>
<ul>
	<li><b>Needs attention</b> — a health-based violation that EPA’s records show as not yet resolved, or a latest lead result above the action level. Something current.</li>
	<li><b>Worth knowing</b> — a health-based violation in the last five years that has since been resolved, or PFOA or PFOS measured above 4 ppt.</li>
	<li><b>No concerns on record</b> — none of the above. This is not a guarantee: it can also reflect limited testing, and each report lists what the record does not cover.</li>
</ul>
<p>The same rule gives each contaminant card its mark. Measured levels shown on the cards never change the bottom line on their own.</p>

<h2>Sources</h2>
<ul>
	<li><b>EPA Safe Drinking Water Information System (SDWIS)</b>, {m.sdwis_quarter} extract — water systems, the counties they serve, violations and lead results. States report this to EPA; gaps and delays exist.</li>
	<li><b>EPA Community Water System Service Area Boundaries</b> — the shaded service areas. Some are supplied by utilities, some are modelled estimates.</li>
	<li><b>EPA UCMR 5</b> — PFAS sampling, 2023 through {m.ucmr5_through}. It covers systems serving 3,300 people or more and a sample of 800 smaller ones; campgrounds and other transient systems were not included.</li>
	<li><b>EPA Six-Year Review 4</b> — measured levels of arsenic, nitrate, fluoride, disinfection byproducts and radioactive elements from routine testing, 2012–2019. It is the most recent national release of actual test results, and it is old: each figure is shown with its year. Not every state or utility is in it.</li>
	<li><b>USGS Estimated Use of Water, 2015</b> — the share of residents on private wells.</li>
	<li><b>US Census Bureau</b> — county boundaries, 2024 population estimates, the address lookup, and ZIP Code Tabulation Areas (2024 Gazetteer) for ZIP search.</li>
</ul>

<h2>What the terms mean</h2>
<ul>
	<li><b>Community water system</b>: a utility serving homes year-round. Other public systems (schools, campgrounds) are listed under each county but do not affect the map colours.</li>
	<li><b>Contaminant over the legal limit</b>: a violation of a maximum contaminant or disinfectant level since {m.recent_since}.</li>
	<li><b>Health-based violation</b>: EPA’s category — limit exceedances plus treatment-technique failures. One type is excluded from counts: the October 2024 lead-pipe inventory deadline, a paperwork requirement that about 6,800 systems missed. It still appears in each utility’s list, labelled.</li>
	<li><b>Unresolved</b>: EPA’s record shows the system has not yet returned to compliance.</li>
	<li><b>Lead</b>: the utility’s most recent 90th-percentile tap sample against the 15 ppb action level.</li>
	<li><b>PFAS above 4 ppt</b>: at least one sample of PFOA or PFOS over EPA’s 2024 limit. Compliance is judged on a yearly average and is not required until 2029, so this flags a finding, not a violation. Three other PFAS have limits of 10 ppt; they are shown on each utility’s page but are not part of this flag, because EPA has proposed withdrawing them.</li>
	<li><b>New this quarter</b>: first reported to EPA after {m.changes_since}.</li>
</ul>

<h2>Limits worth knowing</h2>
<ul>
	<li><b>“Share of people” figures are estimates.</b> EPA usually lists one county per utility. We split each utility’s reported population across the counties its service area reaches, weighted by county population.</li>
	<li><b>Utilities report their own population served.</b> Wholesalers and resort towns can report more people than live in the county.</li>
	<li><b>No violation on record is not proof of clean water</b> — it can also mean little testing or late reporting. A violation on record is not proof of unsafe water today.</li>
	<li><b>Service-area shapes are approximate.</b> Your bill is the authority on who supplies you.</li>
	<li><b>Private wells are not covered</b> by any of this data. See <a href="/wells">private wells</a>.</li>
	<li><b>Territories</b> other than Puerto Rico are not on the map.</li>
</ul>

<h2>Why three answers and not a score</h2>
<p>
	A numeric score or letter grade would fold together missed paperwork, a one-off exceedance and long-running
	contamination, and would reward utilities that test less. The three answers above each map to a specific kind of
	record, and the report always shows which one.
</p>

<h2>Privacy</h2>
<p>
	Address searches are sent from your browser straight to the US Census Bureau’s geocoder to find coordinates.
	ZIP codes are looked up inside your browser and are not sent anywhere.
	This site does not store or log what you type. There are no accounts and no advertising.
</p>

<h2>Reuse</h2>
<p>
	The data on this site may be reused under the
	<a href="https://creativecommons.org/licenses/by/4.0/">Creative Commons Attribution 4.0</a> licence: credit
	“Water Atlas, based on US EPA and other public data”. The code is MIT-licensed. The federal records it is built
	from are in the public domain.
</p>

<h2>Updates</h2>
<p>EPA refreshes its extract quarterly. This build is from {m.built}; see <a href="/changes">what’s new</a>.</p>
