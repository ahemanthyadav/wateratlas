<script lang="ts">
	import MapLink from '$lib/components/MapLink.svelte';
	import StatusIcon from '$lib/components/StatusIcon.svelte';
	import { num, pct } from '$lib/format';
	import { date, LINKS, SI_TITLE, type SiStatus } from '$lib/intl/si';
	import SiSearch from '$lib/intl/si/SiSearch.svelte';

	let { data } = $props();
	const m = $derived(data.si);
	const c = $derived(m.counts);
	const since = $derived(date(m.window_start));
	const levels: SiStatus[] = ['act', 'watch', 'ok', 'unknown'];
	const count = (l: SiStatus) => c[`status_${l}`] ?? 0;
	const users = (l: SiStatus) => (l === 'unknown' ? undefined : c[`users_${l}`]);
	const firstYear = $derived(m.files[0]?.year);
	const latest = $derived(m.files[m.files.length - 1]);
</script>

<svelte:head>
	<title>Slovenia: drinking-water monitoring results by supply zone · Water Atlas</title>
	<meta name="description" content="State drinking-water monitoring results for every supply zone in Slovenia: E. coli, lead, PFAS, nitrate, arsenic and pesticides, from NIJZ and NLZOH's published files." />
</svelte:head>

<p class="crumbs"><a href="/international">Countries</a> › Slovenia</p>
<p class="eyebrow">Slovenia · <span lang="sl">Slovenija</span></p>
<h1>Drinking water in Slovenia, supply zone by supply zone</h1>
<MapLink region="si" />

<h2>What this covers</h2>
<p>
	The results of Slovenia’s state drinking-water monitoring (<span lang="sl">Monitoring pitne vode</span>, MPV), which the
	National Laboratory of Health, Environment and Food (NLZOH) runs for the Ministry of Health with the National
	Institute of Public Health (NIJZ). For each of {num(c.zones_tested)} supply zones (<span lang="sl">oskrbovalna območja</span>)
	sampled since {since} there is a report: {num(c.samples)} samples and {num(c.results)} results, with lead, PFAS,
	nitrate, arsenic, pesticides and bacteria, through {date(m.data_through)}. A supply zone is an area where the water is
	considered the same; a town can have several, and a small zone can serve a single village. Zones with sampled users
	add up to about {num(c.users_tested)} people.
</p>
<p>
	Small zones are sampled only once or twice a year, so the bottom line looks at three years of samples. A further
	{num(count('unknown'))} zones appear in the files from {firstYear} on but have no sample since {since}; they are shown
	as “no recent tests”.{#if c.zones_renumbered} {num(c.zones_renumbered)} older zone numbers that reappear under a new
	number are left out of the counts.{/if}
</p>

<h2>What it does not cover</h2>
<ul>
	<li><b>Legal violations or enforcement.</b> Slovenia publishes no open register of them. Everything here is a test result.</li>
	<li><b>The operators’ own checks</b> (<span lang="sl">notranji nadzor</span>), which are far more frequent. Each operator publishes them on its own web site, mostly as PDFs.</li>
	<li><b>Whether the water may be drunk today.</b> Boil-water notices and use restrictions come from the operator and are not in this data.</li>
	<li><b>Your own tap.</b> Samples are taken at a tap in a building in the zone (often a school, kindergarten or public building); lead in particular depends on each building’s pipes.</li>
	<li><b>Private wells and very small supplies</b> outside the monitoring programme (7.7% of people in 2023, according to <a href="https://nijz.si/moje-okolje/pitna-voda/dostop-do-zdravstveno-ustrezne-pitne-vode-v-sloveniji/" target="_blank" rel="noopener">NIJZ</a>).</li>
	<li><b>Zone boundaries.</b> No open map of supply-zone outlines was found, so the map shows one point per zone: the average position of its sampling points, rounded to about 1 km.</li>
</ul>

<h2>How the bottom line is decided</h2>
<p>{m.status_rule}</p>
<p class="note">
	Limits are those of the <a href={LINKS.decree} target="_blank" rel="noopener">Drinking Water Decree (Uredba o pitni vodi), Annex 1</a>,
	which transposes the EU Drinking Water Directive 2020/2184. For what a parameter means for health, see
	<a href={LINKS.nijz} target="_blank" rel="noopener">NIJZ’s drinking-water pages</a> (<span lang="sl">Pitna voda</span>).
</p>

<h2>Sources and licences</h2>
<ul>
	{#each m.sources as s (s.name)}
		<li><a href={s.url} target="_blank" rel="noopener">{s.name}</a> — {s.publisher}. Licence: {s.licence}. Retrieved {date(s.retrieved)}.<br /><span class="meta">Attribution: {s.attribution}</span></li>
	{/each}
</ul>
<p class="note">
	The monitoring files are public-sector information from the state programme run by NLZOH and NIJZ. Slovenian law
	(ZDIJZ) allows anyone to reuse freely available public information, commercially or not, with the source named, and
	NIJZ publishes its other drinking-water data under CC BY 4.0. These pages reproduce the results per supply zone, with
	the source named; sampling-point names and addresses are left out. The bottom line is Water Atlas’s own reading and is
	not endorsed by NIJZ or NLZOH. Report errors on the <a href="/corrections">corrections page</a>.
</p>
<p class="note">Files used: {#each m.files as f, i (f.year)}{i ? ', ' : ''}<a href={f.url}>{f.heading ?? f.year}</a>{/each} (latest file dated {date(latest?.vintage)}).</p>

<SiSearch />

<h2>Supply zones by bottom line</h2>
<div class="levels">
	{#each levels as l (l)}
		<div class="lv {l}"><StatusIcon tone={l} size={22} /><div><b>{num(count(l))}</b> <span>{SI_TITLE[l]}</span><span class="meta">{pct((100 * count(l)) / c.zones)} of zones{#if users(l) != null} · {num(users(l))} users{/if}</span></div></div>
	{/each}
</div>
<p class="note">
	Users are the operator-reported number of people served by each zone, as given in the monitoring files.
	{#if m.act_drivers.length}Parameters behind the “needs attention” zones:
		{#each m.act_drivers as d, i (d.name)}{i ? '; ' : ' '}{d.name} ({num(d.zones)}){/each}.{/if}
</p>

<div class="scroll">
	<table>
		<thead><tr><th>Statistical region</th><th class="n">Zones</th><th class="n">Needs attention</th><th class="n">Worth knowing</th><th class="n">No concerns</th><th class="n">No recent tests</th></tr></thead>
		<tbody>
			{#each m.regions as r (r.code)}
				<tr><td>{r.name}</td><td class="n">{num(r.zones)}</td><td class="n">{num(r.act ?? 0)}</td><td class="n">{num(r.watch ?? 0)}</td><td class="n">{num(r.ok ?? 0)}</td><td class="n">{num(r.unknown ?? 0)}</td></tr>
			{/each}
		</tbody>
	</table>
</div>
<p class="note">Regions have different numbers of small zones and are sampled for different parameters, so these counts are not a ranking. {#if c.zones_no_point}{num(c.zones_no_point)} zones have no sampling coordinates in the files and are not on the map.{/if}</p>

<style>
	.levels { display: grid; grid-template-columns: repeat(auto-fill, minmax(170px, 1fr)); gap: 8px; margin: 10px 0; }
	.lv { display: flex; gap: 10px; align-items: center; border: 1px solid var(--line); border-radius: var(--radius); padding: 10px 12px; background: var(--surface); }
	.lv b { font-size: 20px; display: block; }
	.lv span { display: block; font-size: 13.5px; }
	.scroll { overflow-x: auto; }
</style>
