<script lang="ts">
	import MapLink from '$lib/components/MapLink.svelte';
	import StatusIcon from '$lib/components/StatusIcon.svelte';
	import { num, pct } from '$lib/format';
	import { date, ES_TITLE, MINISTRY_WATER, RD_3_2023, SINAC_CITIZEN, type EsStatus } from '$lib/intl/es';
	import EsSearch from '$lib/intl/es/EsSearch.svelte';

	let { data } = $props();
	const m = $derived(data.es);
	const first = $derived(m.window_start.slice(0, 4));
	const last = $derived(m.data_through.slice(0, 4));
	const levels: EsStatus[] = ['act', 'watch', 'ok', 'unknown'];
	const count = (l: EsStatus) => m.counts[`status_${l}`] ?? 0;
</script>

<svelte:head>
	<title>Spain drinking water by distribution network and municipality · Water Atlas</title>
	<meta name="description" content="Tap-water test results for every distribution network and municipality in Spain, from the health ministry's SINAC files: E. coli, nitrate, lead, arsenic, PFAS, pesticides and disinfection by-products." />
</svelte:head>

<p class="crumbs"><a href="/international">Countries</a> › Spain</p>
<p class="eyebrow">Outside the US</p>
<h1>Spain <span class="local" lang="es">España</span></h1>
<MapLink region="es" />

<h2>What this covers</h2>
<p>
	Every analysis result reported to SINAC (<i lang="es">Sistema de Información Nacional de Agua de Consumo</i>), the
	national drinking-water information system, in {first} and {last}: {num(m.counts.results)} results from
	{num(m.counts.samples)} samples, {num(m.counts.health_results)} of them for parameters with a health-based legal limit.
	They cover {num(m.counts.networks)} distribution networks (<i lang="es">redes de distribución</i>) sampled in {last}, in
	{num(m.counts.municipalities_with_networks)} of Spain’s {num(m.counts.municipalities)} municipalities. Most results come
	from the operators’ own monitoring (<i lang="es">autocontrol</i>); the rest from regional health authorities and
	follow-up samples. Data runs to {date(m.data_through)}: the ministry publishes each year’s file about a year later.
</p>

<h2>What it does not cover</h2>
<ul>
	<li>Legal decisions. The published files carry no verdict (<i lang="es">apta / no apta</i>) and no limits; Water Atlas compares each result with the values in Real Decreto 3/2023 itself. Everything here is a test result.</li>
	<li>Whether the water may be drunk today. When a limit is exceeded, the regional health authority decides on restrictions and the operator and town hall tell residents; those notices are not in the files.</li>
	<li>Your own tap. Samples are taken at plants, tanks, network points and some taps; the files do not say which, and lead depends on the pipes in your building.</li>
	<li>Which network supplies your street. A municipality can have several networks; the files name them but give no outlines.</li>
	<li>Private wells, bottled water, and anything after {date(m.data_through)}. PFAS are four substances only (the sum of 20 PFAS was not yet required).</li>
</ul>

<h2>How the bottom line is decided</h2>
<p>{m.status_rule}</p>
<p class="note">Limits are those of <a href={RD_3_2023} target="_blank" rel="noopener">Real Decreto 3/2023</a> (annex I and the annex IV watch list), which transposes the EU Drinking Water Directive, with the transitional values in force in {first}–{last} (lead 10 µg/L, chromium 50 µg/L, PFOA, PFOS, PFNA and PFHxS 0.07 µg/L each). The files report results below the quantification limit as 0 or as that limit, with no “&lt;” sign, so a result exactly at a limit is counted as meeting it. For what a parameter means for health, see the <a href={MINISTRY_WATER} target="_blank" rel="noopener">Ministry of Health’s drinking-water pages</a> and your regional health authority.</p>

<h2>Sources and licences</h2>
<ul>
	{#each m.sources as s (s.url)}
		<li><a href={s.url} target="_blank" rel="noopener">{s.name}</a> — {s.publisher}. Licence: <a href={s.licence_url} target="_blank" rel="noopener">{s.licence}</a>.{#if s.updated} Last updated by the ministry {date(s.updated)};{/if} retrieved {date(s.retrieved)}.<br /><span class="meta">Attribution: {s.attribution}</span></li>
	{/each}
</ul>
<p class="note">The ministry’s legal notice allows reuse, including modification, for any purpose, as long as the source and the date of the last update are cited and the content is not distorted. The summaries on these pages are derived from those files by Water Atlas and are not endorsed by the ministry. The ministry’s own search, with the official bulletins, is the <a href={SINAC_CITIZEN} target="_blank" rel="noopener">SINAC citizen site</a>. Report errors on the <a href="/corrections">corrections page</a>.</p>

<EsSearch />

<h2>Distribution networks by bottom line</h2>
<div class="levels">
	{#each levels as l (l)}
		<div class="lv {l}"><StatusIcon tone={l} size={22} /><div><b>{num(count(l))}</b> <span>{ES_TITLE[l]}</span><span class="meta">{pct((100 * count(l)) / m.counts.networks)} of networks</span></div></div>
	{/each}
</div>
<p class="note">Counts of networks sampled in {last}, not of people: the files give no population per network, and many are small village networks.{#if m.counts.networks_older} Another {num(m.counts.networks_older)} networks appear only in {first} (probably renamed, merged or closed) and are left out.{/if}
	Parameters behind the most “needs attention” networks:
	{#each m.act_drivers as d, i (d.name)}{i ? '; ' : ' '}{d.name} ({num(d.networks)}){/each}.</p>

<div class="scroll">
	<table>
		<thead><tr><th>Autonomous community</th><th class="n">Networks</th><th class="n">Needs attention</th><th class="n">Worth knowing</th><th class="n">No concerns</th><th class="n">No recent tests</th></tr></thead>
		<tbody>
			{#each m.regions as r (r.name)}
				<tr><td>{r.name}</td><td class="n">{num(r.networks)}</td><td class="n">{num(r.act ?? 0)}</td><td class="n">{num(r.watch ?? 0)}</td><td class="n">{num(r.ok ?? 0)}</td><td class="n">{num(r.unknown ?? 0)}</td></tr>
			{/each}
		</tbody>
	</table>
</div>
<p class="note">Communities divide their supply into networks differently and test at different rates, so these counts are not a ranking.</p>

<style>
	.local { font-weight: 400; color: var(--muted); font-size: 0.6em; }
	.levels { display: grid; grid-template-columns: repeat(auto-fill, minmax(170px, 1fr)); gap: 8px; margin: 10px 0; }
	.lv { display: flex; gap: 10px; align-items: center; border: 1px solid var(--line); border-radius: var(--radius); padding: 10px 12px; background: var(--surface); }
	.lv b { font-size: 20px; display: block; }
	.lv span { display: block; font-size: 13.5px; }
	.scroll { overflow-x: auto; }
</style>
