<script lang="ts">
	import StatusBanner from '$lib/components/StatusBanner.svelte';
	import { dataUrl } from '$lib/data';
	import { num } from '$lib/format';
	import {
		brVerdict, date, DECRETO_5440, GROUP_ORDER, limit, pname, POINT, result, SISAGUA, SRC, sysName, TIPO, VIGIAGUA, when
	} from '$lib/intl/br';
	import BrCard from '$lib/intl/br/BrCard.svelte';

	let { data } = $props();
	const s = $derived(data.system);
	const sinceYear = $derived(data.br.window_start.slice(0, 4));
	const name = $derived(sysName(s.name));
	const v = $derived(brVerdict(s, sinceYear));
	const tipo = $derived(TIPO[s.tipo]);
	const cards = $derived(new Map((s.cards ?? []).map((c) => [c.grp, c])));
	// Most serious first, untested last; within a level keep the fixed group order.
	const RANK = { act: 0, watch: 1, ok: 2, unknown: 3 } as const;
	const groups = $derived(
		[...GROUP_ORDER].sort((a, b) => RANK[cards.get(a)?.state ?? 'unknown'] - RANK[cards.get(b)?.state ?? 'unknown'])
	);
	const failed = $derived(s.failed ?? []);
	const healthFails = $derived(failed.filter((f) => f.health));
	const indFails = $derived(failed.filter((f) => !f.health));
	const where = $derived([s.mun_name, s.uf].filter(Boolean).join(', '));
	const operator = $derived(s.operator ? sysName(s.operator) : '');
	const treatment = $derived(
		[s.filtration ? 'filtration' : '', s.disinfection ? 'disinfection' : ''].filter(Boolean).join(' and ')
	);
	const sourceKind = $derived(
		s.surface && s.ground ? 'surface water and groundwater' : s.surface ? 'surface water' : s.ground ? 'groundwater' : ''
	);
</script>

<svelte:head>
	<title>{name}{where ? ` (${where})` : ''} tap water · Brazil · Water Atlas</title>
	<meta name="description" content="{name}, {tipo.label.toLowerCase()}{where ? ` in ${where}` : ''}: {v.title.toLowerCase()}. Test results for E. coli, lead, arsenic, nitrate, fluoride, pesticides and disinfection by-products from SISAGUA." />
</svelte:head>

<p class="crumbs">
	<a href="/international">Countries</a> › <a href="/br">Brazil</a>
	{#if s.uf_name}{' › '}{s.uf_name}{/if}
	{#if s.mun}{' › '}<a href="/br/municipio/{s.mun}">{s.mun_name}</a>{/if}
</p>

<p class="eyebrow">{tipo.label} report</p>
<h1>{name}</h1>
<p class="sub">
	<span lang="pt-BR">{tipo.pt}</span> {s.id}{where ? ` · ${where}` : ''}
	{#if operator}<br />Run by {operator}{#if s.inst_short && !operator.toUpperCase().includes(s.inst_short)} ({s.inst_short}){/if}{/if}
	{#if s.pop}<br />Registered as serving about {num(s.pop)} people{s.reg_year ? ` (${s.reg_year} register)` : ''}{/if}
</p>
{#if s.municipios && s.municipios.length > 1}
	<p class="serves">
		Serves {#each s.municipios.slice(0, 12) as m, i (m.code)}{i ? ', ' : ''}<a href="/br/municipio/{m.code}">{m.name}</a>{#if m.pop} <span class="meta">({num(m.pop)})</span>{/if}{/each}{#if s.municipios.length > 12} and {s.municipios.length - 12} more municípios{/if}.
	</p>
{/if}
{#if !s.registered}
	<p class="callout">This system has test results but is not in SISAGUA’s register of population served for {sinceYear} or later. It may have been merged, renamed or closed; check the município page for the systems registered today.</p>
{/if}

<StatusBanner verdict={v} />
<p class="note">A test result, not a legal violation. Data through {date(data.br.data_through)}; {num(s.n_samples ?? 0)} individual samples since {sinceYear} ({num(s.n_vig ?? 0)} health surveillance, {num(s.n_ctl ?? 0)} operator){s.n_months ? ` and ${num(s.n_months)} months of operator reports` : ''}{s.last_test ? `; latest ${date(s.last_test)}` : ''}.</p>

<h2 id="quality">What’s in the water</h2>
<p class="note">Each card shows the latest test of one group of health-based parameters and the legal limit it is compared with (Portaria GM/MS 888/2021). “Not tested” is not the same as “below the limit”. PFAS are not part of Brazil’s standard and are never tested.</p>
<div class="grid">
	{#each groups as g (g)}<BrCard grp={g} card={cards.get(g)} {sinceYear} />{/each}
</div>

<section class="actions">
	<h2 id="actions">What you can do</h2>
	<ul>
		<li><b>Check current advice.</b> When a test fails, the operator must tell the health authority and alert the people affected, and the municipal health department (<i lang="pt-BR">Secretaria Municipal de Saúde</i>, water-quality surveillance) decides what follows. Ask them, or the operator, whether any notice applies to you.</li>
		<li><b>Read your water bill.</b> By law (<a href={DECRETO_5440} target="_blank" rel="noopener">Decreto nº 5.440/2005</a>) every bill must carry a monthly summary of the water-quality tests, and the operator must publish a yearly report by 15 March that marks every result outside the standard.</li>
		<li><b>Ask the operator.</b> {operator ? `${operator} runs` : 'The operator runs'} this system. The same decree requires operators to answer complaints about water quality in writing within 30 days.</li>
		<li><b>Remember your building’s own pipes and tank.</b> Samples inside buildings can differ from the network because of the building’s own pipes and storage. For what a parameter means for health, see the <a href={VIGIAGUA} target="_blank" rel="noopener">Ministry of Health’s Vigiagua pages</a>.</li>
	</ul>
</section>

<h2>More about this system</h2>

<details class="section" open={healthFails.length > 0}>
	<summary>Tests over a health-based limit <small>{healthFails.length ? `${healthFails.length}${healthFails.length >= 60 ? '+' : ''} since ${sinceYear}` : `none since ${sinceYear}`}</small></summary>
	<div class="inner">
		{#if healthFails.length}
			<table>
				<thead><tr><th>Date</th><th>Parameter</th><th class="n">Result</th><th>Limit</th><th>Where</th><th></th></tr></thead>
				<tbody>
					{#each healthFails as f, i (i)}
						<tr><td>{f.monthly ? when(f.date, true).replace('in ', '') : date(f.date)}</td><td>{pname(f.name)}</td>
							<td class="n">{result(f.rq, f.unit, f.monthly)}{#if f.odd} <span class="meta">(possible unit error)</span>{/if}</td>
							<td>{limit(f.vmp, f.unit, f.name, f.vmin)}</td>
							<td>{POINT[f.point]} <span class="meta">({SRC[f.src]})</span></td>
							<td>{#if f.open}<b>latest test</b>{/if}</td></tr>
					{/each}
				</tbody>
			</table>
		{:else}
			<p>Every health-based test since {sinceYear} met its limit.</p>
		{/if}
		{#if s.dbp?.length}
			<p class="note">12-month averages over the limit: {#each s.dbp as d, i (d.name)}{i ? '; ' : ''}{pname(d.name)} {d.avg12} (limit {d.vmp}, {d.n} results){/each}. Disinfection by-products are judged on this average; the files do not identify sampling points, so it is taken over the whole system.</p>
		{/if}
	</div>
</details>

<details class="section">
	<summary>Indicator tests <small>{s.n_ind_recent ? `${num(s.n_ind_recent)} outside the reference in the last 12 months` : 'none outside the reference in the last 12 months'}</small></summary>
	<div class="inner">
		<p class="note">Indicators are not health limits: turbidity, free chlorine, colour, pH and total coliforms show whether treatment and the network are working; aluminium, iron, hardness and the like affect taste and appearance. Only total coliforms at the treatment outlet affect the bottom line.</p>
		{#if s.indicators?.length}
			<table>
				<thead><tr><th>Indicator</th><th class="n">Samples tested</th><th class="n">Outside the reference</th><th>Latest outside</th></tr></thead>
				<tbody>
					{#each s.indicators as r (r.name)}
						<tr><td>{pname(r.name)}</td><td class="n">{num(r.n)}</td><td class="n">{num(r.n_over ?? 0)}</td><td>{date(r.last_over)}</td></tr>
					{/each}
				</tbody>
			</table>
		{/if}
		{#if indFails.length}
			<p class="note">Latest indicator results outside the reference:</p>
			<table>
				<thead><tr><th>Date</th><th>Indicator</th><th class="n">Result</th><th>Reference</th><th>Where</th></tr></thead>
				<tbody>
					{#each indFails.slice(0, 20) as f, i (i)}
						<tr><td>{f.monthly ? when(f.date, true).replace('in ', '') : date(f.date)}</td><td>{pname(f.name)}</td><td class="n">{result(f.rq, f.unit, f.monthly)}</td><td>{limit(f.vmp, f.unit, f.name, f.vmin)}</td><td>{POINT[f.point]}</td></tr>
					{/each}
				</tbody>
			</table>
		{/if}
	</div>
</details>

<details class="section">
	<summary>About this record</summary>
	<div class="inner">
		<dl class="facts">
			<dt>SISAGUA code</dt><dd>{s.id}</dd>
			<dt>Type</dt><dd>{tipo.label} <span class="meta" lang="pt-BR">({tipo.pt})</span></dd>
			{#if operator}<dt>Operator</dt><dd>{operator}</dd>{/if}
			{#if sourceKind}<dt>Water source</dt><dd>{sourceKind}</dd>{/if}
			{#if treatment}<dt>Treatment</dt><dd>{treatment}</dd>{/if}
			{#if s.pop}<dt>People served</dt><dd>about {num(s.pop)} (operator’s estimate in the {s.reg_year} register)</dd>{/if}
			<dt>Tests</dt><dd>{num(s.n_samples ?? 0)} individual samples from {date(s.first_test)} to {date(s.last_test)}{s.n_months ? `; operator’s monthly reports for ${num(s.n_months)} months` : ''}</dd>
		</dl>
		<p class="note">“Treatment outlet” and “distribution network” samples describe the system; samples “inside a building” were taken at a tap or tank after the building’s own storage and can reflect its plumbing. Intake (raw water) samples are not used.</p>
	</div>
</details>

<p class="note" style="margin-top:22px">
	Source: Ministério da Saúde, <a href={SISAGUA} target="_blank" rel="noopener">SISAGUA</a> open data (licence unresolved; see the <a href="/br">Brazil page</a>).
	<a href={dataUrl(`intl/br/system/${s.id}.json`)}>This summary as JSON</a> ·
	<a href="/br">How the bottom line is decided</a> ·
	<a href="/corrections">Report an error</a>
</p>

<style>
	.grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(215px, 1fr)); gap: 10px; margin: 10px 0 4px; }
	.serves { font-size: 14px; }
	.actions ul { list-style: none; padding: 0; margin: 0; display: grid; gap: 8px; }
	.actions li { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); padding: 12px 14px; font-size: 14.5px; }
	table { font-size: 13.5px; }
</style>
