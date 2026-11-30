<script lang="ts">
	import MapLink from '$lib/components/MapLink.svelte';
	import StatusIcon from '$lib/components/StatusIcon.svelte';
	import { num, pct } from '$lib/format';
	import { date, month, MOENV_PFAS, MOENV_WATER, STANDARDS, TW_TITLE, type TwStatus } from '$lib/intl/tw';
	import TwSearch from '$lib/intl/tw/TwSearch.svelte';

	let { data } = $props();
	const m = $derived(data.tw);
	const c = $derived(m.counts);
	const levels: TwStatus[] = ['act', 'watch', 'ok', 'unknown'];
	const count = (l: TwStatus) => c[`status_${l}`] ?? 0;
</script>

<svelte:head>
	<title>Taiwan tap water by township · Water Atlas</title>
	<meta name="description" content="Official monthly tap-water inspection results for every township and district in Taiwan: lead, bacteria, nitrate, arsenic, disinfection by-products and more, from the Ministry of Environment's open data." />
</svelte:head>

<p class="crumbs"><a href="/international">Countries</a> › Taiwan</p>
<p class="eyebrow">Outside the US</p>
<h1>Taiwan <span class="zh" lang="zh-Hant">臺灣</span></h1>
<MapLink region="tw" />

<h2>What this covers</h2>
<p>
	Every month, local environmental agencies take samples from taps on the public water supply and test them against
	Taiwan’s Drinking Water Quality Standards (<span lang="zh-Hant">飲用水水質標準</span>); the Ministry of Environment
	(<span lang="zh-Hant">環境部</span>) publishes each result with the standard it was compared with. These pages report
	them for each of Taiwan’s {num(c.townships)} townships and districts (<span lang="zh-Hant">鄉鎮市區</span>):
	{num(c.samples)} samples and {num(c.results)} results from {month(m.first_date)} to {date(m.data_through)}, taken at
	{num(c.points)} sampling points supplied by {num(c.plants)} treatment plants and booster stations. That includes
	{num(c.lead_results)} lead results. Each page also lists which plants supplied the samples.
</p>
<p class="note">
	The Ministry’s open data only reaches back about two and a half years, so Water Atlas keeps a dated copy at each
	refresh and the history grows from {date(m.history.first_snapshot)}. The latest data was about
	{Math.round((+new Date(m.built) - +new Date(m.data_through)) / 2.63e9)} months old when this was built.
</p>

<p>
	<b>Why townships.</b> Each sample names the township where the tap is and the plant that supplies it. Townships have official, openly
	licensed outlines and are where people know they live; plant names are not standardised in the data (booster stations
	and water towers appear alongside plants), and no supply-area map is published. So the report is per township, and
	the plants are listed on each page. A failure at one plant is only cleared by a later passing sample from the same plant.
</p>

<h2>What it does not cover</h2>
<ul>
	<li>Legal violations or penalties. Everything here is a test result.</li>
	<li>Whether the water may be drunk today. When a sample fails, the local environmental agency follows up with the supplier; those notices are not in this data.</li>
	<li>Your own tap. These are spot checks at a handful of taps per township; how often a township is sampled varies (the count is on each page).</li>
	<li>The suppliers’ own, far more frequent monitoring (Taiwan Water Corporation, Taipei Water Department), private wells, simple water systems and water dispensers.</li>
	<li>Exact sampling addresses. The data gives a street address for each tap; to avoid pointing at anyone’s home, these pages show only the township and the supplying plant.</li>
</ul>

<h2>How the bottom line is decided</h2>
<p>{m.status_rule}</p>
<p class="note">
	Which parameters count as health-based follows the <a href={STANDARDS} target="_blank" rel="noopener">Drinking Water Quality Standards</a>:
	the bacteriological standards and the chemical substances listed as “affecting health” or “possibly affecting health”.
	Physical standards, substances “affecting palatability”, free chlorine and pH are treated as indicators. The PFAS
	standards apply from {date(m.pfas_from)} (<a href={MOENV_PFAS} target="_blank" rel="noopener">Ministry of Environment, PFAS</a>).
	For what a parameter means for health, see the <a href={MOENV_WATER} target="_blank" rel="noopener">Ministry of Environment’s water pages</a>.
</p>

<h2>Sources and licences</h2>
<ul>
	{#each m.sources as s (s.url)}
		<li><a href={s.url} target="_blank" rel="noopener">{s.name}</a> — {s.publisher}. Licence: <a href={s.licence_url} target="_blank" rel="noopener">{s.licence}</a>. Retrieved {date(s.retrieved)}.<br /><span class="meta">Attribution: {s.attribution}</span></li>
	{/each}
</ul>
<p class="note">The summaries on these pages are derived from those files by Water Atlas and are not endorsed by the Ministry of Environment or the National Land Surveying and Mapping Center. Report errors on the <a href="/corrections">corrections page</a>.</p>

<TwSearch />

<h2>Townships by bottom line</h2>
<div class="levels">
	{#each levels as l (l)}
		<div class="lv {l}"><StatusIcon tone={l} size={22} /><div><b>{num(count(l))}</b> <span>{TW_TITLE[l]}</span><span class="meta">{pct((100 * count(l)) / c.townships)} of townships</span></div></div>
	{/each}
</div>
<p class="note">Counts of townships, not of people.
	{#if m.drivers.length}Parameters behind the flagged townships:
		{#each m.drivers as d, i (d.name)}{i ? '; ' : ' '}{d.name}{d.cls === 'indicator' ? ' (indicator)' : ''} ({num(d.townships)}){/each}.{/if}
	{#if c.samples_unassigned}{num(c.samples_unassigned)} samples name a plant instead of a township and are left out.{/if}</p>

<div class="scroll">
	<table>
		<thead><tr><th>County or city</th><th class="n">Townships</th><th class="n">Samples</th><th class="n">Needs attention</th><th class="n">Worth knowing</th><th class="n">No concerns</th><th class="n">No recent tests</th></tr></thead>
		<tbody>
			{#each m.counties as r (r.code)}
				<tr><td>{r.name_en} <span class="meta" lang="zh-Hant">{r.name}</span></td><td class="n">{num(r.townships)}</td><td class="n">{num(r.samples ?? 0)}</td><td class="n">{num(r.act ?? 0)}</td><td class="n">{num(r.watch ?? 0)}</td><td class="n">{num(r.ok ?? 0)}</td><td class="n">{num(r.unknown ?? 0)}</td></tr>
			{/each}
		</tbody>
	</table>
</div>
<p class="note">Local agencies sample at different rates and test different parameters, so these counts are not a ranking of counties.</p>

<style>
	.zh { font-weight: 400; color: var(--muted); font-size: 0.6em; }
	.levels { display: grid; grid-template-columns: repeat(auto-fill, minmax(170px, 1fr)); gap: 8px; margin: 10px 0; }
	.lv { display: flex; gap: 10px; align-items: center; border: 1px solid var(--line); border-radius: var(--radius); padding: 10px 12px; background: var(--surface); }
	.lv b { font-size: 20px; display: block; }
	.lv span { display: block; font-size: 13.5px; }
	.scroll { overflow-x: auto; }
</style>
