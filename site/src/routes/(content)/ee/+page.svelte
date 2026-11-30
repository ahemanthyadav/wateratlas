<script lang="ts">
	import MapLink from '$lib/components/MapLink.svelte';
	import StatusIcon from '$lib/components/StatusIcon.svelte';
	import { dataUrl } from '$lib/data';
	import { num, pct } from '$lib/format';
	import { date, EE_TITLE, HEALTH_BOARD_WATER, pname, purpose, REGULATION, type EeStatus } from '$lib/intl/ee';
	import EeSearch from '$lib/intl/ee/EeSearch.svelte';

	let { data } = $props();
	const m = $derived(data.ee);
	const c = $derived(m.counts);
	const since = $derived(m.window_start.slice(0, 4));
	const levels: EeStatus[] = ['act', 'watch', 'ok', 'unknown'];
	const count = (l: EeStatus) => c[`status_${l}`] ?? 0;
	const people = (l: EeStatus) => c[`people_${l}`] ?? 0;
	const own = $derived(m.purposes.find((p) => p.purpose === 'Enesekontroll')?.n ?? 0);
	const approx = $derived((c.map_settlement ?? 0));
</script>

<svelte:head>
	<title>Estonia drinking water by water system · Water Atlas</title>
	<meta name="description" content="The Health Board's published drinking-water test results for every water system in Estonia: E. coli, lead, PFAS, nitrate, fluoride and more, with the inspector's verdict on each result." />
</svelte:head>

<p class="crumbs"><a href="/international">Countries</a> › Estonia</p>
<p class="eyebrow">Outside the US</p>
<h1>Estonia <span class="et" lang="et">Eesti</span></h1>
<MapLink region="ee" />

<h2>What this covers</h2>
<p>
	The drinking-water test results that the Health Board (<i lang="et">Terviseamet</i>) publishes for the
	{num(c.systems)} water systems (<i lang="et">veevärgid</i>) under its supervision, which serve about
	{num(c.consumers)} people by the register’s own counts: {num(c.samples)} samplings since {since} and
	{num(c.results)} results, each with the inspector’s verdict, “meets the requirements” or “does not”. Data runs to
	{date(m.data_through)}. A water system is one network with its own sources, from a city’s mains to a single
	school or care home on its own well.
</p>
<p>
	<b>Which samples are published.</b> The Health Board says its open data contain “only the water samples that are
	subject to publication” and, for water systems, “only samples of the water systems under supervision”
	(<i lang="et">“Veeproovide puhul esitatakse ainult avalikustamisele kuuluvad veeproovid. Veevärkide puhul esitatakse
	ainult järelevalve aluste veevärkide veeproovid.”</i>). It does not spell out which samples are left out. What is
	published includes the operators’ own compulsory monitoring ({pct((100 * own) / c.samples)} of samplings), analyses
	operators commission, and the Health Board’s own monitoring and hazard checks:
	{#each m.purposes.slice(0, 5) as p, i (p.purpose)}{i ? '; ' : ' '}{purpose(p.purpose)} {num(p.n)}{/each}.
</p>

<h2>What it does not cover</h2>
<ul>
	<li>Legal violations or enforcement: Estonia publishes no open register of them. Everything here is a test result, plus the Health Board’s latest overall rating of each system.</li>
	<li>Whether the water may be drunk today. When a result fails, the Health Board assesses the risk and the operator informs consumers; those notices are not in this data.</li>
	<li>Private wells. The Health Board says about 15% of people in Estonia get their water from privately owned wells, and there is no official data on its quality (<a href={HEALTH_BOARD_WATER} target="_blank" rel="noopener">Terviseamet</a>).</li>
	<li>Your own tap. Samples are taken at the plant, in the network and at some consumers’ taps; lead depends on the pipes in your building.</li>
	<li>The latest months in full. The files are updated daily, but the newest sampling in them is from {date(m.data_through)}, and {m.data_through.slice(0, 4)} so far has fewer published samplings per month than earlier years. The Health Board does not say why.</li>
	<li>Bottled natural mineral and spring water. Their {num(c.samples_other_water ?? 0)} samplings in the files are left out.</li>
</ul>

<h2>How the bottom line is decided</h2>
<p>{m.status_rule}</p>
<p class="note">
	Which parameters are health-based limits, indicators or radiological screening values follows the drinking-water
	regulation, <a href={REGULATION} target="_blank" rel="noopener">Sotsiaalministri määrus nr 61</a> (2019, amended 2023),
	which transposes the EU Drinking Water Directive 2020/2184; the limits on each page are quoted from it. The pass/fail
	verdict is always the inspector’s, as published. For what a parameter means for health, see the
	<a href={HEALTH_BOARD_WATER} target="_blank" rel="noopener">Health Board’s drinking-water pages</a>.
</p>

<h2>Sources and licences</h2>
<ul>
	{#each m.sources as s (s.name)}
		<li><a href={s.url} target="_blank" rel="noopener">{s.name}</a> — {s.publisher}. Licence: <a href={s.licence_url} target="_blank" rel="noopener">{s.licence}</a>. Retrieved {date(s.retrieved)}.{#if s.portal} <a href={s.portal} target="_blank" rel="noopener">Open-data portal entry</a>.{/if}<br /><span class="meta">Attribution: {s.attribution}</span></li>
	{/each}
</ul>
<p class="callout">
	<b>Share-alike.</b> The Health Board publishes these data under
	<a href={m.data_licence.licence_url} target="_blank" rel="noopener">{m.data_licence.licence}</a>. The Estonian pages and
	the data files behind them (<a href={dataUrl('intl/ee/meta.json')}>/v1/intl/ee/</a>) are adapted from them and are
	shared under the same licence, CC BY-SA 3.0, not under the CC BY licence of the rest of Water Atlas. If you reuse
	them, credit “Terviseamet – vee terviseohutuse infosüsteem; adapted by Water Atlas” and share your version alike.
	See <a href={dataUrl('intl/ee/LICENCE.txt')}>LICENCE.txt</a>.
</p>
<p class="note">The summaries on these pages are derived by Water Atlas and are not endorsed by the Health Board. Report errors on the <a href="/corrections">corrections page</a>.</p>

<EeSearch />

<h2>Water systems by bottom line</h2>
<div class="levels">
	{#each levels as l (l)}
		<div class="lv {l}"><StatusIcon tone={l} size={22} /><div><b>{num(count(l))}</b> <span>{EE_TITLE[l]}</span><span class="meta">{pct((100 * count(l)) / c.systems)} of systems · {num(people(l))} people</span></div></div>
	{/each}
</div>
<p class="note">
	Systems in the current register. People are the consumer counts operators report to the register, so a large city
	system with one finding moves many people into a level. {#if c.systems_older}Another {num(c.systems_older)} systems
	appear only in older samples (probably closed or merged) and are left out.{/if}
	{#if m.act_drivers.length}Parameters behind the “needs attention” systems:
		{#each m.act_drivers as d, i (d.name)}{i ? '; ' : ' '}{pname(d.name)} ({num(d.systems)}){/each}.{/if}
	{#if c.rated_noncompliant}The Health Board rates {num(c.rated_noncompliant)} systems “does not comply” in the register, most for iron, manganese or other indicators.{/if}
</p>

<div class="scroll">
	<table>
		<thead><tr><th>County (<span lang="et">maakond</span>)</th><th class="n">Systems</th><th class="n">People</th><th class="n">Needs attention</th><th class="n">Worth knowing</th><th class="n">No concerns</th><th class="n">No recent tests</th></tr></thead>
		<tbody>
			{#each m.counties as r (r.name)}
				<tr><td>{r.name}</td><td class="n">{num(r.systems)}</td><td class="n">{num(r.people ?? 0)}</td><td class="n">{num(r.act ?? 0)}</td><td class="n">{num(r.watch ?? 0)}</td><td class="n">{num(r.ok ?? 0)}</td><td class="n">{num(r.unknown ?? 0)}</td></tr>
			{/each}
		</tbody>
	</table>
</div>
<p class="note">
	Counties test at different rates and have different groundwater, so these counts are not a ranking. On the map,
	{num(c.map_register ?? 0)} systems are placed at the register’s coordinate, {num(c.map_points_sampling ?? 0)} at their
	sampling points, and {num(approx)} at the centre of a village or town they serve (approximate).
</p>

<style>
	.et { font-weight: 400; color: var(--muted); font-size: 0.6em; }
	.levels { display: grid; grid-template-columns: repeat(auto-fill, minmax(190px, 1fr)); gap: 8px; margin: 10px 0; }
	.lv { display: flex; gap: 10px; align-items: center; border: 1px solid var(--line); border-radius: var(--radius); padding: 10px 12px; background: var(--surface); }
	.lv b { font-size: 20px; display: block; }
	.lv span { display: block; font-size: 13.5px; }
	.scroll { overflow-x: auto; }
</style>
