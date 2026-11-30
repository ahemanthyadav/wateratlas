<script lang="ts">
	import MapLink from '$lib/components/MapLink.svelte';
	import StatusIcon from '$lib/components/StatusIcon.svelte';
	import { longDate, num, pct } from '$lib/format';
	import { CL_TITLE, MINSAL, month, SISS_QUALITY, type ClStatus } from '$lib/intl/cl';
	import ClSearch from '$lib/intl/cl/ClSearch.svelte';

	let { data } = $props();
	const m = $derived(data.cl);
	const c = $derived(m.counts);
	const levels: ClStatus[] = ['act', 'watch', 'ok', 'unknown'];
	const count = (l: ClStatus) => c[`status_${l}`] ?? 0;
	// North to south.
	const ORDER = ['CL15', 'CL01', 'CL02', 'CL03', 'CL04', 'CL05', 'CL13', 'CL06', 'CL07', 'CL16', 'CL08', 'CL09', 'CL14', 'CL10', 'CL11', 'CL12'];
	const regions = $derived(
		[...m.regions].sort((a, b) => (a.code ? ORDER.indexOf(a.code) : 99) - (b.code ? ORDER.indexOf(b.code) : 99))
	);
</script>

<svelte:head>
	<title>Chile drinking water by service area · Water Atlas</title>
	<meta name="description" content="Monthly drinking-water compliance for Chile’s {c.services} urban service areas, from the water regulator SISS: arsenic, lead, nitrate, bacteria, disinfection by-products and more, against the national standard NCh409/1." />
</svelte:head>

<p class="crumbs"><a href="/international">Countries</a> › Chile</p>
<p class="eyebrow">Outside the US</p>
<h1>Chile</h1>
<MapLink region="cl" />

<h2>What this covers</h2>
<p>
	The monthly results the water regulator, the Superintendencia de Servicios Sanitarios (SISS), publishes for every
	urban drinking-water service: {num(c.services)} service areas (<i lang="es">servicios</i>, usually a town or a part of a
	city) run by {num(c.companies)} regulated water companies (<i lang="es">empresas sanitarias</i>). For each service and
	each of the 43 parameters in the national standard NCh409/1, SISS gives the limit, the month’s average and its
	verdict: <i lang="es">Cumple</i> (complies) or <i lang="es">No Cumple</i> (does not comply). They include arsenic, lead,
	nitrate, coliform bacteria, disinfection by-products, solvents and pesticides. The status uses {month(m.window_start)}
	to {month(m.data_through)} ({num(c.tests)} monthly results); service pages also list failures back to {month(m.history_start)}.
	SISS publishes each month about two months later.
</p>

<h2>What it does not cover</h2>
<ul>
	<li><b>Rural water systems.</b> Rural drinking-water committees and cooperatives (<i lang="es">Agua Potable Rural</i>, APR, now <i lang="es">Servicios Sanitarios Rurales</i>) are not in these files. If your water comes from an APR, it is not here.</li>
	<li><b>Individual samples.</b> SISS publishes one monthly average per parameter, not each sample. A <i lang="es">No Cumple</i> can mean the average was over the limit or that some samples were, even with an acceptable average.</li>
	<li><b>Independent testing.</b> The results are the companies’ own monitoring (<i lang="es">autocontrol</i>), reported to SISS and evaluated by it against NCh409/1. Fines, sanctions and orders are not in this data.</li>
	<li><b>Exact service boundaries.</b> SISS gives the service name only. We place each service in one or more comunas by its name (see the sources below); {num(c.services_unplaced ?? 0)} small services could not be placed with confidence and are left off the map, though they have pages. The comuna map shows where services are, not who is served.</li>
	<li><b>PFAS and other substances outside NCh409/1</b>, private wells and bottled water.</li>
</ul>

<h2>How the bottom line is decided</h2>
<p>{m.status_rule}</p>
<p class="note">Limits are those of NCh409/1:2005 as printed in SISS’s files. For what a substance means for health, see the <a href={MINSAL} target="_blank" rel="noopener">Ministry of Health (MINSAL)</a> and your regional health authority (SEREMI de Salud); SISS explains the standard on its <a href={SISS_QUALITY} target="_blank" rel="noopener">water-quality page</a>.</p>

<h2>Sources and licences</h2>
<ul>
	{#each m.sources as s (s.url)}
		<li><a href={s.url} target="_blank" rel="noopener">{s.name}</a> — {s.publisher}. Licence: {#if s.licence_url}<a href={s.licence_url} target="_blank" rel="noopener">{s.licence}</a>{:else}{s.licence}{/if}. Retrieved {longDate(s.retrieved)}.<br /><span class="meta">Attribution: {s.attribution}</span></li>
	{/each}
</ul>
<p class="note">SISS publishes its datasets on Chile’s open-data portal (datos.gob.cl) under a Creative Commons Attribution licence; these monthly files are reproduced per service the same way, with attribution and links to SISS for the original files. The bottom line is Water Atlas’s own reading and is not endorsed by SISS. Report errors, including a service placed in the wrong comuna, on the <a href="/corrections">corrections page</a>.</p>

<ClSearch />

<h2>Service areas by bottom line</h2>
<div class="levels">
	{#each levels as l (l)}
		<div class="lv {l}"><StatusIcon tone={l} size={22} /><div><b>{num(count(l))}</b> <span>{CL_TITLE[l]}</span><span class="meta">{pct((100 * count(l)) / c.services)} of service areas</span></div></div>
	{/each}
</div>
<p class="note">Counts of service areas, not of people: SISS publishes no population per service, and some service areas cover whole cities while others serve a few hundred households.
	{#if m.act_drivers.length}Parameters behind the “needs attention” services:
		{#each m.act_drivers as d, i (d.name)}{i ? '; ' : ' '}{d.name} ({num(d.services)}){/each}.{/if}
	{num(c.failures)} monthly results did not meet the standard in the last 12 months.</p>

<div class="scroll">
	<table>
		<thead><tr><th>Region</th><th class="n">Service areas</th><th class="n">Needs attention</th><th class="n">Worth knowing</th><th class="n">No concerns</th><th class="n">No recent tests</th></tr></thead>
		<tbody>
			{#each regions as r (r.code ?? 'none')}
				<tr><td>{r.name ?? 'Not placed'}</td><td class="n">{num(r.services)}</td><td class="n">{num(r.act ?? 0)}</td><td class="n">{num(r.watch ?? 0)}</td><td class="n">{num(r.ok ?? 0)}</td><td class="n">{num(r.unknown ?? 0)}</td></tr>
			{/each}
		</tbody>
	</table>
</div>
<p class="note">Regions differ in their water sources and in how many small services they have, so these counts are not a ranking.</p>

<details class="section">
	<summary>Water companies <small>{m.companies.length}</small></summary>
	<div class="inner">
		<div class="scroll">
			<table>
				<thead><tr><th>Company</th><th class="n">Service areas</th><th class="n">Needs attention</th><th class="n">Worth knowing</th></tr></thead>
				<tbody>
					{#each m.companies as co (co.name)}
						<tr><td>{co.name}</td><td class="n">{num(co.services)}</td><td class="n">{num(co.act ?? 0)}</td><td class="n">{num(co.watch ?? 0)}</td></tr>
					{/each}
				</tbody>
			</table>
		</div>
	</div>
</details>
{#if m.siss_notes?.length}
	<details class="section">
		<summary>SISS’s notes to the latest file <small lang="es">in Spanish</small></summary>
		<div class="inner"><ul lang="es">{#each m.siss_notes as n (n)}<li>{n}</li>{/each}</ul></div>
	</details>
{/if}
<p class="note">Built {longDate(m.built)} from SISS files through {month(m.data_through)}.</p>

<style>
	.levels { display: grid; grid-template-columns: repeat(auto-fill, minmax(170px, 1fr)); gap: 8px; margin: 10px 0; }
	.lv { display: flex; gap: 10px; align-items: center; border: 1px solid var(--line); border-radius: var(--radius); padding: 10px 12px; background: var(--surface); }
	.lv b { font-size: 20px; display: block; }
	.lv span { display: block; font-size: 13.5px; }
	.scroll { overflow-x: auto; }
</style>
