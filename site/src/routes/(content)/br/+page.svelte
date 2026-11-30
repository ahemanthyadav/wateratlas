<script lang="ts">
	import MapLink from '$lib/components/MapLink.svelte';
	import StatusIcon from '$lib/components/StatusIcon.svelte';
	import { num, pct } from '$lib/format';
	import { BR_TITLE, date, pname, VIGIAGUA, type BrStatus } from '$lib/intl/br';
	import BrSearch from '$lib/intl/br/BrSearch.svelte';

	let { data } = $props();
	const m = $derived(data.br);
	const c = $derived(m.counts);
	const since = $derived(m.window_start.slice(0, 4));
	const levels: BrStatus[] = ['act', 'watch', 'ok', 'unknown'];
	const saa = (l: BrStatus) => c[`saa_${l}`] ?? 0;
	const sac = (l: BrStatus) => c[`sac_${l}`] ?? 0;
	const pop = (l: BrStatus) => c[`pop_${l}`] ?? 0;
	const popAll = $derived(levels.reduce((a, l) => a + pop(l), 0));
</script>

<svelte:head>
	<title>Brazil drinking water by water system and município · Water Atlas</title>
	<meta name="description" content="Test results for every registered water system in Brazil, from the Ministry of Health’s SISAGUA: E. coli, lead, arsenic, nitrate, fluoride, pesticides and disinfection by-products." />
</svelte:head>

<p class="crumbs"><a href="/international">Countries</a> › Brazil</p>
<p class="eyebrow">Brazil · <span lang="pt-BR">Brasil</span></p>
<h1>Drinking water in Brazil</h1>
<MapLink region="br" />

<h2>What this covers</h2>
<p>
	A report for each water system (<i lang="pt-BR">sistema de abastecimento de água</i>, SAA) and each collective
	alternative supply with recent tests (<i lang="pt-BR">solução alternativa coletiva</i>, SAC: community wells,
	condominium and company supplies, water trucks) registered in SISAGUA, the Ministry of Health’s drinking-water information system, and
	a page for each of Brazil’s {num(c.municipios)} municípios listing the systems that serve it. It uses
	{num(c.samples)} individual samples ({num(c.results)} results) and {num(c.monthly_tests)} parameter tests counted in the
	operators’ monthly reports, from {since} to {date(m.data_through)}: both the operators’ own monitoring
	(<i lang="pt-BR">controle</i>) and the health sector’s independent sampling (<i lang="pt-BR">vigilância</i>).
	In all, {num(c.saa)} water systems and {num(c.sac)} alternative supplies, registered as serving about
	{num(Math.round(popAll / 1e6))} million people.
</p>

<h2>What it does not cover</h2>
<ul>
	<li>Legal violations or enforcement: Brazil publishes no open register of them. Everything here is a test result.</li>
	<li>Whether the water may be drunk today. When a test fails, the operator and the municipal health department decide what to do and tell residents; those notices are not in this data.</li>
	<li>Your own tap. Many samples are taken at the treatment plant or in the street network; a building’s own pipes and water tank (<i lang="pt-BR">caixa d’água</i>) can change the water.</li>
	<li>Individual supplies (<i lang="pt-BR">soluções alternativas individuais</i>: private wells, cisterns serving one household). They are in SISAGUA but are not water systems.</li>
	<li>PFAS: they are not part of Brazil’s drinking-water standard, so they are not tested.</li>
	<li>Where each system’s pipes run. Systems are placed by the municípios they serve; there is no open map of service areas.</li>
</ul>

<h2>How the bottom line is decided</h2>
<p>{m.status_rule}</p>
<p class="note">Limits are those of the national drinking-water standard, Portaria GM/MS nº 888/2021 (Anexo XX of Portaria de Consolidação nº 5/2017); each chemical result in the files carries its own limit. For what a parameter means for health, see the <a href={VIGIAGUA} target="_blank" rel="noopener">Ministry of Health’s Vigiagua pages</a> and your municipal health department.</p>

<h2>Sources and licences</h2>
<ul>
	{#each m.sources as s (s.name)}
		<li><a href={s.url} target="_blank" rel="noopener">{s.name}</a> — {s.publisher}. Licence: <a href={s.licence_url} target="_blank" rel="noopener">{s.licence}</a>. Retrieved {date(s.retrieved)}.<br /><span class="meta">Attribution: {s.attribution}</span></li>
	{/each}
</ul>
<p class="note">Every SISAGUA dataset on the federal open-data portal (dados.gov.br) is published under a Creative Commons Attribution licence, and the Ministry of Health’s open-data plan allows the data to be used, reused and redistributed with the source cited. These pages reproduce it per system with attribution; the bottom line is Water Atlas’s own reading and is not endorsed by the ministry. Report errors on the <a href="/corrections">corrections page</a>.</p>

<BrSearch />

<h2>Water systems by bottom line</h2>
<div class="levels">
	{#each levels as l (l)}
		<div class="lv {l}"><StatusIcon tone={l} size={22} /><div><b>{num(saa(l))}</b> <span>{BR_TITLE[l]}</span><span class="meta">{pct((100 * saa(l)) / c.saa)} of water systems (SAA)</span></div></div>
	{/each}
</div>
<p class="note">
	Counts of water systems (SAA), not of people. People on systems in each group, as registered:
	{#each levels as l, i (l)}{i ? '; ' : ' '}{BR_TITLE[l].toLowerCase()} {num(Math.round(pop(l) / 1e6 * 10) / 10)} million{/each}
	(water systems and alternative supplies together). Alternative supplies (SAC):
	{#each levels as l, i (l)}{i ? '; ' : ' '}{BR_TITLE[l].toLowerCase()} {num(sac(l))}{/each}; most of those with no recent tests are small.
	Parameters behind the most “needs attention” systems:
	{#each m.act_drivers as d, i (d.name)}{i ? '; ' : ' '}{pname(d.name)} ({num(d.systems)}){/each}.
</p>

<div class="scroll">
	<table>
		<thead><tr><th>State</th><th class="n">Water systems</th><th class="n">Needs attention</th><th class="n">Worth knowing</th><th class="n">No concerns</th><th class="n">No recent tests</th><th class="n">Alternative supplies</th></tr></thead>
		<tbody>
			{#each m.states as r (r.code)}
				<tr><td>{r.name}</td><td class="n">{num(r.saa)}</td><td class="n">{num(r.act ?? 0)}</td><td class="n">{num(r.watch ?? 0)}</td><td class="n">{num(r.ok ?? 0)}</td><td class="n">{num(r.unknown ?? 0)}</td><td class="n">{num(r.sac ?? 0)}</td></tr>
			{/each}
		</tbody>
	</table>
</div>
<p class="note">States test and report at different rates, so these counts are not a ranking of states.</p>

<style>
	.levels { display: grid; grid-template-columns: repeat(auto-fill, minmax(170px, 1fr)); gap: 8px; margin: 10px 0; }
	.lv { display: flex; gap: 10px; align-items: center; border: 1px solid var(--line); border-radius: var(--radius); padding: 10px 12px; background: var(--surface); }
	.lv b { font-size: 20px; display: block; }
	.lv span { display: block; font-size: 13.5px; }
	.scroll { overflow-x: auto; }
</style>
