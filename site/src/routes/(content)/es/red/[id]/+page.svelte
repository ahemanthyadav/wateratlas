<script lang="ts">
	import StatusBanner from '$lib/components/StatusBanner.svelte';
	import { dataUrl } from '$lib/data';
	import { num } from '$lib/format';
	import {
		date, esVerdict, GROUP_ORDER, KIND_LABEL, limit, MINISTRY_WATER, netName, SINAC_CITIZEN, value
	} from '$lib/intl/es';
	import EsCard from '$lib/intl/es/EsCard.svelte';

	let { data } = $props();
	const n = $derived(data.net);
	const first = $derived(data.es.window_start.slice(0, 4));
	const last = $derived(data.es.data_through.slice(0, 4));
	const range = $derived(`${first}–${last}`);
	const name = $derived(netName(n.name));
	const v = $derived(esVerdict(n, first, last));
	const cards = $derived(new Map((n.cards ?? []).map((c) => [c.grp, c])));
	// Most serious first, untested last; within a level keep the fixed group order.
	const RANK = { act: 0, watch: 1, ok: 2, unknown: 3 } as const;
	const groups = $derived(
		[...GROUP_ORDER].sort((a, b) => RANK[cards.get(a)?.state ?? 'unknown'] - RANK[cards.get(b)?.state ?? 'unknown'])
	);
	const failed = $derived(n.failed ?? []);
	const health = $derived(failed.filter((f) => f.kind === 'limit' || f.kind === 'cond' || f.kind === 'watchlist'));
	const ind = $derived(failed.filter((f) => f.kind === 'unfit' || f.kind === 'micro' || f.kind === 'indicator'));
	const where = $derived([n.muni_name, n.prov_name].filter((x, i, a) => x && a.indexOf(x) === i).join(', '));
	const others = $derived((n.munis ?? []).filter((m) => m.code !== n.muni));
</script>

<svelte:head>
	<title>{name}{n.muni_name ? ` (${n.muni_name})` : ''} tap water · Spain · Water Atlas</title>
	<meta name="description" content="{name} distribution network{where ? ` in ${where}` : ''}: {v.title.toLowerCase()}. Test results for E. coli, nitrate, lead, arsenic, PFAS, pesticides and disinfection by-products." />
</svelte:head>

<p class="crumbs">
	<a href="/international">Countries</a> › <a href="/es">Spain</a>
	{#if n.ccaa}{' › '}{n.ccaa}{/if}
	{#if n.muni}{' › '}<a href="/es/municipio/{n.muni}">{n.muni_name}</a>{/if}
</p>

<p class="eyebrow">Distribution network report</p>
<h1>{name}</h1>
<p class="sub">
	Distribution network (<span lang="es">red de distribución</span>){where ? ` · ${where}` : ''}
	{#if n.operator}<br />Operated by {n.operator}{/if}
	{#if others.length}<br />Its results also name {#each others as m, i (m.code)}{i ? ', ' : ''}<a href="/es/municipio/{m.code}">{m.name}</a>{/each}.{/if}
</p>
{#if !n.current}
	<p class="callout">This network has results in {first} but none in {last}. It may have been renamed, merged or closed, so these results may not describe the water supplied today. Check the municipality’s page for its current networks.</p>
{/if}

<StatusBanner verdict={v} />
<p class="note">A test result, not a legal finding. Data through {date(data.es.data_through)}; {num(n.n_samples ?? 0)} samples in {range}{n.last_sample ? `, the latest on ${date(n.last_sample)}` : ''}.</p>

<h2 id="quality">What’s in the water</h2>
<p class="note">Each card shows the latest result for one group of parameters and the legal limit in Real Decreto 3/2023 it is compared with (the files carry no limits). “Not tested” is not the same as “below the limit”.</p>
<div class="grid">
	{#each groups as g (g)}<EsCard grp={g} card={cards.get(g)} {range} />{/each}
</div>

<section class="actions">
	<h2 id="actions">What you can do</h2>
	<ul>
		<li><b>Check current advice.</b> If a limit is exceeded, the regional health authority decides whether the water is fit to drink and the operator and town hall must inform residents. Ask your town hall (<i lang="es">ayuntamiento</i>) or your regional health authority (<i lang="es">consejería de sanidad</i>{n.ccaa ? `, ${n.ccaa}` : ''}).</li>
		<li><b>Read the official bulletins.</b> The Ministry of Health’s <a href={SINAC_CITIZEN} target="_blank" rel="noopener">SINAC citizen site</a> shows the latest analysis bulletins for this network with the legal value of every parameter: choose the community, the province{n.muni_name ? ` and ${n.muni_name}` : ''}.</li>
		<li><b>Ask the operator.</b> {n.operator ? `${n.operator} runs` : 'The operator runs'} this network and can explain a result and what is being done about it.</li>
		<li><b>Ask about lead in your building.</b> Lead at the tap usually comes from a building’s own pipes, which most of these samples do not describe. General information is on the <a href={MINISTRY_WATER} target="_blank" rel="noopener">Ministry of Health’s drinking-water pages</a>.</li>
	</ul>
</section>

<h2>More about this network</h2>

<details class="section" open={health.some((f) => f.kind === 'limit')}>
	<summary>Results over a health-based limit <small>{health.length ? `${health.length} in ${range}` : `none in ${range}`}</small></summary>
	<div class="inner">
		{#if health.length}
			<table>
				<thead><tr><th>Date</th><th>Parameter</th><th class="n">Result</th><th>Limit</th><th></th></tr></thead>
				<tbody>
					{#each health as f, i (i)}
						<tr><td>{date(f.date)}</td><td>{f.name}{#if f.point}<br /><span class="meta">{f.point}</span>{/if}</td><td class="n">{value(f.value, f.unit)}</td>
							<td>{limit(f.lim, f.unit)}{#if f.lim_alt}<br /><span class="meta">{value(f.lim_alt, f.unit)} in some areas</span>{/if}</td>
							<td>{#if f.open}<b>latest result</b>{:else if f.kind !== 'limit'}{KIND_LABEL[f.kind]}{/if}</td></tr>
					{/each}
				</tbody>
			</table>
			{#if (n.n_cond_dbp ?? 0) > 0}<p class="note">Chlorate and chlorite between 0.25 and 0.70 mg/L are listed but do not change the bottom line: 0.70 mg/L is the limit wherever chlorine dioxide or hypochlorite is used for disinfection, as in most networks.</p>{/if}
		{:else}
			<p>Every health-based result in {range} met its limit.</p>
		{/if}
	</div>
</details>

<details class="section">
	<summary>Indicator results out of range <small>{n.n_ind || n.n_unfit || n.n_micro ? `${ind.length}${ind.length >= 60 ? '+' : ''} listed` : 'none'}</small></summary>
	<div class="inner">
		<p class="note">Indicators (<i lang="es">parámetros indicadores de calidad</i>) are not health limits: going over their value does not make the water unfit (Real Decreto 3/2023, article 6.2) unless it also passes the higher “unfit” level. Only those unfit-level results and indicator bacteria in {last} affect the bottom line.</p>
		{#if ind.length}
			<table>
				<thead><tr><th>Date</th><th>Parameter</th><th class="n">Result</th><th>Value</th><th></th></tr></thead>
				<tbody>
					{#each ind as f, i (i)}
						<tr><td>{date(f.date)}</td><td>{f.name}</td><td class="n">{value(f.value, f.unit)}</td>
							<td>{f.name === 'pH' ? '6.5 to 9.5' : limit(f.lim, f.unit)}{#if f.unfit != null}<br /><span class="meta">unfit above {value(f.unfit, f.unit)}</span>{/if}</td>
							<td>{KIND_LABEL[f.kind]}</td></tr>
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
			<dt>Network</dt><dd>{n.name}</dd>
			{#if n.operator}<dt>Operator</dt><dd>{n.operator} <span class="meta">(<span lang="es">organismo gestor</span>)</span></dd>{/if}
			<dt>Samples</dt><dd>{num(n.n_samples ?? 0)} from {date(n.first_sample)} to {date(n.last_sample)}, at {num(n.n_points ?? 0)} sampling points; {num(n.n_health_samples ?? 0)} with health-based tests</dd>
			<dt>Health authority samples</dt><dd>{num(n.n_vigilancia ?? 0)} <span class="meta">(<span lang="es">vigilancia sanitaria</span>; the rest are the operator’s own monitoring)</span></dd>
			{#if n.muni}<dt>Municipality</dt><dd><a href="/es/municipio/{n.muni}">{n.muni_name}</a> (INE {n.muni})</dd>{/if}
			<dt>Record id</dt><dd>{n.id} <span class="meta">(Water Atlas: INE code and a hash of the province and network name)</span></dd>
		</dl>
		<p class="note">The files do not say whether a sampling point is at the plant, a tank, in the network or at a tap; every result is reported against the network, and so is it here. Results below the quantification limit are reported as 0 or as that limit.</p>
	</div>
</details>

<p class="note" style="margin-top:22px">
	Source: Ministerio de Sanidad – SINAC, Información al ciudadano {first} and {last} (last updated {date(data.es.sources[0]?.updated)}).
	<a href={dataUrl(`intl/es/red/${n.id}.json`)}>This record as JSON</a> ·
	<a href="/es">How the bottom line is decided</a> ·
	<a href="/corrections">Report an error</a>
</p>

<style>
	.grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(215px, 1fr)); gap: 10px; margin: 10px 0 4px; }
	.actions ul { list-style: none; padding: 0; margin: 0; display: grid; gap: 8px; }
	.actions li { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); padding: 12px 14px; font-size: 14.5px; }
	table { font-size: 13.5px; }
</style>
