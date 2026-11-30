<script lang="ts">
	import MapLink from '$lib/components/MapLink.svelte';
	import { dataUrl } from '$lib/data';
	import { num, pct } from '$lib/format';
	import { RAL_REASONS, STATUS_LABEL, dateIe, type IeStatus } from '$lib/intl/ie';
	import StatusPill from '$lib/intl/ie/StatusPill.svelte';
	import ZoneSearch from '$lib/intl/ie/ZoneSearch.svelte';

	let { data } = $props();
	const m = $derived(data.ie);
	const c = $derived(m.counts);
	const LEVELS: IeStatus[] = ['act', 'watch', 'ok', 'unknown'];
	const share = (n: number) => (c.people ? (100 * n) / c.people : 0);
</script>

<svelte:head>
	<title>Ireland: public water supplies · Water Atlas</title>
	<meta name="description" content="A report for each of Ireland’s {num(c.zones)} public water supply zones, from the EPA’s Remedial Action List and regulatory test results." />
</svelte:head>

<p class="crumbs"><a href="/international">Countries</a> › Ireland</p>
<p class="eyebrow">Ireland</p>
<h1>Public water supplies in Ireland</h1>
<MapLink region="ie" />

<h2>What this covers</h2>
<p>
	A report for each of the {num(c.zones)} public water supply zones run by Uisce Éireann, which together serve about
	{num(c.people)} people. A supply zone is the area served by one water supply; the EPA, the drinking-water regulator,
	judges compliance zone by zone. Each report shows whether the zone is on the EPA’s Remedial Action List and, where
	the EPA’s test results are loaded, what was tested and what failed.
</p>

<h2>What it does not cover</h2>
<ul>
	<li>Group water schemes and private supplies, including household wells. They are not in Uisce Éireann’s list of zones.</li>
	<li>Live notices. Boil water and do-not-consume notices are on <a href="https://www.water.ie/?map=supply-and-service-updates" rel="noopener" target="_blank">Uisce Éireann’s supply and service updates</a>; check there first.</li>
	<li>Addresses. There is no open map of zone boundaries, so search is by zone or local authority name. Uisce Éireann can tell you which zone you are in.</li>
	<li>Your own tap. Lead in particular usually comes from pipes inside a building, not from the supply.</li>
</ul>

<h2 id="bottom-line">How the bottom line is decided</h2>
<p>{m.status_rule}</p>
{#if m.results_loaded}
	<p class="note">
		Test results from {dateIe(m.window_start)} to {dateIe(m.results_through)}; “the last 12 months” starts {dateIe(m.recent_start)}.
		Remedial Action List: {m.ral_list ?? 'latest published'}.
	</p>
{:else}
	<div class="callout">
		<b>The EPA’s test results are not in this build yet.</b> Only the Remedial Action List ({m.ral_list ?? 'latest'}) has been
		checked, so zones not on it show “No recent tests”, which here means “not checked yet”, not “no concerns”. The
		results can be searched zone by zone on <a href="https://www.water.ie/help/water-quality/results/allresults" rel="noopener" target="_blank">Uisce Éireann’s website</a>.
	</div>
{/if}

<h2>Sources and licences</h2>
<ul class="sources">
	{#each m.sources as s (s.name)}
		<li>
			<a href={s.url} rel="noopener" target="_blank">{s.name}</a>, {s.publisher}.
			Licence: <a href={s.licence_url} rel="noopener" target="_blank">{s.licence}</a>. <span class="meta">Retrieved: {s.retrieved}.</span>
			<br /><span class="meta">{s.attribution}</span>
		</li>
	{/each}
</ul>
<p class="note">
	The EPA’s data usage policy makes data it produces free to use under CC BY 4.0. Water Atlas shows its test results
	per zone and parameter (how often a parameter failed, when, and the highest failing value); the sample-level data is
	on the EPA’s SAFER-Data site.
</p>

<ZoneSearch />

<h2>Ireland at a glance</h2>
<table class="levels">
	<thead><tr><th>Bottom line</th><th class="n">Zones</th><th class="n">People</th><th class="n">Share of people</th></tr></thead>
	<tbody>
		{#each LEVELS as l (l)}
			<tr>
				<td><StatusPill status={l} /></td>
				<td class="n">{num(c[l])}</td>
				<td class="n">{num(c[`people_${l}`])}</td>
				<td class="n">{pct(share(c[`people_${l}`] ?? 0))}</td>
			</tr>
		{/each}
	</tbody>
</table>
<p class="note">Counts of zones and people, not a ranking. Population is Uisce Éireann’s figure{m.pop_asof ? ` as of ${dateIe(m.pop_asof)}` : ''}.</p>

<h2>On the Remedial Action List</h2>
<p>
	The EPA keeps “a register of public water supplies that are in need of corrective action” and requires Uisce Éireann
	to complete an action programme for each. {num(c.ral)} zones are on the {m.ral_list ?? 'latest'} list.
	<a href="https://www.epa.ie/our-services/compliance--enforcement/drinking-water/remedial-action-list/" rel="noopener" target="_blank">The EPA’s page</a>.
</p>
<table>
	<thead><tr><th>Zone</th><th>Local authority</th><th class="n">People</th><th>Why it is listed</th><th>Fix due</th></tr></thead>
	<tbody>
		{#each data.overview.ral as z (z.code)}
			<tr>
				<td><a href="/ie/zone/{z.code}">{z.name}</a></td>
				<td>{z.la}</td>
				<td class="n">{num(z.pop)}</td>
				<td>{(z.reasons ?? []).map((r) => RAL_REASONS[r]).join('; ')}</td>
				<td>{z.due ?? '–'}</td>
			</tr>
		{/each}
	</tbody>
</table>

<h2>By local authority</h2>
<table>
	<thead><tr><th>Local authority</th><th class="n">Zones</th><th class="n">People</th>{#each LEVELS as l (l)}<th class="n" title={STATUS_LABEL[l]}>{STATUS_LABEL[l]}</th>{/each}</tr></thead>
	<tbody>
		{#each data.overview.las as la (la.slug)}
			<tr>
				<td><a href="/ie/county/{la.slug}">{la.name}</a></td>
				<td class="n">{num(Object.values(la.n).reduce((a, b) => a + (b ?? 0), 0))}</td>
				<td class="n">{num(la.pop)}</td>
				{#each LEVELS as l (l)}<td class="n">{la.n[l] ? num(la.n[l]) : '–'}</td>{/each}
			</tr>
		{/each}
	</tbody>
</table>
<p class="note">Zone counts per bottom line. Built {dateIe(m.built)}. Data files: <a href={dataUrl('intl/ie/meta.json')}>meta.json</a>.</p>

<style>
	table { width: 100%; border-collapse: collapse; font-size: 14px; margin: 8px 0 12px; }
	th, td { text-align: left; vertical-align: top; padding: 6px 8px; border-bottom: 1px solid var(--line); }
	th { color: var(--muted); font-weight: 600; font-size: 13px; }
	.n { text-align: right; white-space: nowrap; }
	.sources li { margin-bottom: 10px; }
</style>
