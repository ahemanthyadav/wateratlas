<script lang="ts">
	import StatusChip from '$lib/components/StatusChip.svelte';
	import { dataUrl } from '$lib/data';
	import { num } from '$lib/format';
	import { date, MINISTRY_WATER, netName, SINAC_CITIZEN } from '$lib/intl/es';

	let { data } = $props();
	const m = $derived(data.muni);
	const first = $derived(data.es.window_start.slice(0, 4));
	const last = $derived(data.es.data_through.slice(0, 4));
	const RANK = { act: 0, watch: 1, ok: 2, unknown: 3 } as const;
	const all = $derived([...(m.networks ?? [])].sort((a, b) => RANK[a.status] - RANK[b.status] || a.name.localeCompare(b.name)));
	const nets = $derived(all.filter((n) => n.current));
	const older = $derived(all.filter((n) => !n.current));
	const one = $derived(nets.length === 1 ? nets[0] : null);
</script>

<svelte:head>
	<title>{m.name} tap water{m.prov_name ? ` · ${m.prov_name}` : ''} · Spain · Water Atlas</title>
	<meta name="description" content="Tap water in {m.name}: the {m.n_networks === 1 ? 'distribution network' : `${m.n_networks} distribution networks`} in the municipality and their test results for E. coli, nitrate, lead, arsenic, PFAS and pesticides." />
</svelte:head>

<p class="crumbs"><a href="/international">Countries</a> › <a href="/es">Spain</a>{#if m.ccaa_name}{' › '}{m.ccaa_name}{/if}{#if m.prov_name && m.prov_name !== m.ccaa_name}{' › '}{m.prov_name}{/if}</p>

<p class="eyebrow">Municipality <span lang="es">(municipio)</span></p>
<h1>{m.name}</h1>
<p class="sub">INE code {m.code}{#if m.prov_name} · province of {m.prov_name}{/if}{#if m.ccaa_name} · {m.ccaa_name}{/if}</p>

<h2>Who supplies the water</h2>
{#if !nets.length}
	<p>The SINAC files for {last} name no distribution network in {m.name}. The municipality may be supplied by a network registered under a neighbouring one, or its results may not be published. That is not the same as clean water: ask the town hall (<i lang="es">ayuntamiento</i>).</p>
{:else if one}
	<p>One distribution network is registered in {m.name}. Its report has the bottom line and every result.</p>
{:else}
	<p>{num(m.n_networks)} distribution networks are registered in {m.name}: often a main network and separate ones for outlying villages, estates or districts. The water can differ from network to network, so each has its own report. Your water bill, operator or town hall can tell you which network is yours.</p>
{/if}

<ul class="nets">
	{#each nets as n (n.id)}
		<li>
			<a href="/es/red/{n.id}"><b>{netName(n.name)}</b></a>
			<StatusChip status={n.status} />
			<span class="meta">{#if n.operator}{n.operator} · {/if}{#if n.last}latest sample {date(n.last)}{/if}</span>
		</li>
	{/each}
</ul>
{#if older.length}
	<details class="section">
		<summary>Networks seen only in {first} <small>{older.length}</small></summary>
		<div class="inner">
			<p class="note">These networks had results in {first} but none in {last}. They may have been renamed, merged or closed; their results may not describe today’s water.</p>
			<ul class="nets">
				{#each older as n (n.id)}
					<li><a href="/es/red/{n.id}"><b>{netName(n.name)}</b></a> <StatusChip status={n.status} /> <span class="meta">{#if n.last}latest sample {date(n.last)}{/if}</span></li>
				{/each}
			</ul>
		</div>
	</details>
{/if}
<p class="note">Each status is about one network and rests on results reported to SINAC in {first}–{last}: a test result, not a legal finding. <a href="/es">How it is decided</a>.</p>

<h2>Official sources</h2>
<ul>
	<li>The <a href={SINAC_CITIZEN} target="_blank" rel="noopener">SINAC citizen site</a> of the Ministry of Health shows the latest official analysis bulletins for each network, with the legal value of every parameter: choose the autonomous community{m.ccaa_name ? ` (${m.ccaa_name})` : ''}, the province and {m.name}.</li>
	<li>Your regional health authority (<i lang="es">consejería de sanidad</i>) and the town hall publish notices when the water should not be drunk. General information is on the <a href={MINISTRY_WATER} target="_blank" rel="noopener">Ministry of Health’s drinking-water pages</a>.</li>
</ul>

<p class="note" style="margin-top:22px">
	Source: Ministerio de Sanidad – SINAC, Información al ciudadano {first} and {last} (last updated {date(data.es.sources[0]?.updated)}); municipality outlines and codes: IGN (CC BY 4.0).
	<a href={dataUrl(`intl/es/municipio/${m.code}.json`)}>This record as JSON</a> ·
	<a href="/corrections">Report an error</a>
</p>

<style>
	.nets { list-style: none; padding: 0; margin: 10px 0; display: grid; gap: 8px; }
	.nets li { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); padding: 10px 14px; display: flex; flex-wrap: wrap; gap: 6px 10px; align-items: center; }
	.nets .meta { flex-basis: 100%; }
</style>
