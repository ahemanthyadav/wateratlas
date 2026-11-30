<script lang="ts">
	import MapLink from '$lib/components/MapLink.svelte';
	import StatusIcon from '$lib/components/StatusIcon.svelte';
	import { num, pct } from '$lib/format';
	import { date, FR_TITLE, MINISTRY_WATER, pname, type FrStatus } from '$lib/intl/fr';
	import FrSearch from '$lib/intl/fr/FrSearch.svelte';

	let { data } = $props();
	const m = $derived(data.fr);
	const since = $derived(m.window_start.slice(0, 4));
	const levels: FrStatus[] = ['act', 'watch', 'ok', 'unknown'];
	const count = (l: FrStatus) => m.counts[`status_${l}`] ?? 0;
</script>

<svelte:head>
	<title>France drinking water by supply zone and commune · Water Atlas</title>
	<meta name="description" content="Official tap-water test results for every supply zone and commune in France: lead, PFAS, nitrate, arsenic, pesticides and bacteria, from the health ministry's open data." />
</svelte:head>

<p class="eyebrow">Outside the US</p>
<h1>France</h1>
<MapLink region="fr" />

<h2>What this covers</h2>
<p>
	Every official tap-water sample the regional health agencies (Agences régionales de santé, ARS) took since
	{since}, for each of France’s {num(m.counts.zones)} supply zones (<i lang="fr">unités de distribution</i>, UDI) and
	the {num(m.counts.communes)} communes they serve: {num(m.counts.samples)} samples and {num(m.counts.results)} results
	that have a legal limit or an indicator reference. Data runs to {date(m.data_through)}. A supply zone is a part of the
	network where the water is considered the same; a large town can have several.
</p>

<h2>What it does not cover</h2>
<ul>
	<li>Legal violations or enforcement: France publishes no open register of them. Everything here is a test result.</li>
	<li>Whether the water may be drunk today. When a limit is exceeded, the ARS decides on restrictions and the operator and town hall tell residents; those notices are not in this data.</li>
	<li>Your own tap. Most samples are taken in the network or at the plant; lead depends on the pipes in your building.</li>
	<li>Private wells and bottled water. Maps of zone boundaries are not shown: the official outlines are not openly licensed everywhere.</li>
</ul>

<h2>How the bottom line is decided</h2>
<p>{m.status_rule}</p>
<p class="note">Health-based limits and indicator references are the ones the French public health code sets, transposing the EU Drinking Water Directive; each result in the files carries the limit it was compared with. For what a parameter means for health, see the <a href={MINISTRY_WATER} target="_blank" rel="noopener">health ministry’s pages on tap water</a> and your regional ARS.</p>

<h2>Sources and licences</h2>
<ul>
	{#each m.sources as s (s.url)}
		<li><a href={s.url} target="_blank" rel="noopener">{s.name}</a> — {s.publisher}. Licence: <a href={s.licence_url} target="_blank" rel="noopener">{s.licence}</a>. Retrieved {date(s.retrieved)}.<br /><span class="meta">Attribution: {s.attribution}</span></li>
	{/each}
</ul>
<p class="note">The summaries on these pages are derived from those files by Water Atlas and are not endorsed by the ministry. Report errors on the <a href="/corrections">corrections page</a>.</p>

<FrSearch />

<h2>Supply zones by bottom line</h2>
<div class="levels">
	{#each levels as l (l)}
		<div class="lv {l}"><StatusIcon tone={l} size={22} /><div><b>{num(count(l))}</b> <span>{FR_TITLE[l]}</span><span class="meta">{pct((100 * count(l)) / m.counts.zones)} of zones</span></div></div>
	{/each}
</div>
<p class="note">Counts of supply zones in the latest two years’ lists, not of people: France publishes no population per zone.{#if m.counts.zones_older} Another {num(m.counts.zones_older)} zones appear only in older lists (probably merged or closed) and are left out.{/if}
	Parameters behind the most “needs attention” zones:
	{#each m.act_drivers as d, i (d.name)}{i ? '; ' : ' '}{pname(d.name)} ({num(d.zones)}){/each}.</p>

<div class="scroll">
	<table>
		<thead><tr><th>Region</th><th class="n">Zones</th><th class="n">Needs attention</th><th class="n">Worth knowing</th><th class="n">No concerns</th><th class="n">No recent tests</th></tr></thead>
		<tbody>
			{#each m.regions as r (r.code)}
				<tr><td>{r.name}</td><td class="n">{num(r.zones)}</td><td class="n">{num(r.act ?? 0)}</td><td class="n">{num(r.watch ?? 0)}</td><td class="n">{num(r.ok ?? 0)}</td><td class="n">{num(r.unknown ?? 0)}</td></tr>
			{/each}
		</tbody>
	</table>
</div>
<p class="note">Regions test different parameters at different rates, so these counts are not a ranking of regions.</p>

<style>
	.levels { display: grid; grid-template-columns: repeat(auto-fill, minmax(170px, 1fr)); gap: 8px; margin: 10px 0; }
	.lv { display: flex; gap: 10px; align-items: center; border: 1px solid var(--line); border-radius: var(--radius); padding: 10px 12px; background: var(--surface); }
	.lv b { font-size: 20px; display: block; }
	.lv span { display: block; font-size: 13.5px; }
	.scroll { overflow-x: auto; }
</style>
