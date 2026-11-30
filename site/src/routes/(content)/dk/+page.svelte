<script lang="ts">
	import MapLink from '$lib/components/MapLink.svelte';
	import StatusIcon from '$lib/components/StatusIcon.svelte';
	import { dataUrl } from '$lib/data';
	import { longDate, num } from '$lib/format';
	import { DK_TITLE, LINKS, type DkStatus } from '$lib/intl/dk';
	import DkMixNote from '$lib/intl/dk/DkMixNote.svelte';
	import DkSearch from '$lib/intl/dk/DkSearch.svelte';

	let { data } = $props();
	const m = $derived(data.dk);
	const c = $derived(m.counts);
	const levels: DkStatus[] = ['act', 'watch', 'ok', 'unknown'];
	let region = $state('');
	const regions = $derived([...new Set(m.municipalities.map((x) => x.region ?? ''))].filter(Boolean).sort());
	const munis = $derived(m.municipalities.filter((x) => !region || x.region === region));
</script>

<svelte:head>
	<title>Denmark: drinking-water test results by waterworks · Water Atlas</title>
	<meta name="description" content="Test results for every Danish public waterworks from GEUS’s Jupiter database: nitrate, PFAS, pesticides, arsenic, E. coli and more, by municipality." />
</svelte:head>

<p class="crumbs"><a href="/international">Countries</a> › Denmark</p>
<p class="eyebrow">Denmark</p>
<h1>Drinking water in Denmark, waterworks by waterworks</h1>
<MapLink region="dk" />

<h2>What this covers</h2>
<p>
	A report for each of Denmark’s {num(c.waterworks)} active public waterworks (<span lang="da">almene vandværker</span>, both
	municipal and consumer-owned) that have drinking-water test results in the national Jupiter database, run by the
	geological survey GEUS. Each report shows the latest result for nitrate, PFAS, pesticides, arsenic, nickel, E. coli and
	about fifty other substances, the date it was taken and the Danish legal limit. Waterworks are grouped by the
	{num(c.municipalities)} municipalities (<span lang="da">kommuner</span>) they stand in.
</p>

<h2>What it does not cover</h2>
<ul>
	<li><b>Your address.</b> There is no open map of which streets each waterworks supplies, and in towns water from several waterworks is mixed. See below.</li>
	<li><b>Private wells and small private supplies</b> (<span lang="da">ikke-almene vandforsyninger</span>), which serve a few per cent of Danes.</li>
	<li><b>Legal violations or orders.</b> Denmark has no open register of them; the reports rest on test results. A result over a limit is a finding, not a legal violation.</li>
	<li><b>Every substance.</b> GEUS publishes the latest result for a fixed list of about fifty substances, plus groups such as pesticides and PFAS. Lead is shown from a separate table and does not set the bottom line.</li>
</ul>

<DkMixNote />

<h2>How the bottom line is decided</h2>
<ul class="levels">
	{#each levels as l (l)}<li><StatusIcon tone={l} size={18} /><b>{DK_TITLE[l]}</b></li>{/each}
</ul>
<p>{m.status_rule}</p>
<p class="note">
	Limits are those of the Danish drinking-water order, <a href={LINKS.law} target="_blank" rel="noopener" lang="da">Bekendtgørelse om vandkvalitet og tilsyn med vandforsyningsanlæg (BEK nr 1272 af 31/10/2025)</a>,
	which transposes the EU Drinking Water Directive 2020/2184 and is stricter for several substances. For what a result
	means for health, see the Danish Environmental Protection Agency’s <a href="https://eng.mst.dk/water/drinking-water" target="_blank" rel="noopener">drinking-water pages</a>
	(<a href="https://mst.dk/erhverv/rent-miljoe-og-sikker-forsyning/drikkevand-og-grundvand/drikkevand" target="_blank" rel="noopener" lang="da">in Danish</a>).
	The US contaminant pages on this site describe US rules and do not apply here.
</p>

<h2>Sources and licences</h2>
<ul>
	{#each m.sources as s (s.name)}
		<li>
			<a href={s.url} target="_blank" rel="noopener">{s.name}</a>, {s.publisher}.
			{#if s.licence_url}<a href={s.licence_url} target="_blank" rel="noopener">{s.licence}</a>{:else}{s.licence}{/if}.
			<span class="meta">{s.attribution} Retrieved {s.retrieved}.</span>
			{#if s.metadata_url}<a class="meta" href={s.metadata_url} target="_blank" rel="noopener">Licence record</a>{/if}
		</li>
	{/each}
</ul>
<p class="note">
	GEUS updates Jupiter daily. This build uses GEUS’s extract of {longDate(m.extract_date)}; the latest sample in it is from
	{longDate(m.data_through)}. Our derived files: <a href={dataUrl('intl/dk/meta.json')}>meta.json</a>,
	<a href={dataUrl('intl/dk/search.json')}>search.json</a>, and one file per waterworks and municipality, under the same
	CC BY 4.0 terms with the attribution above.
</p>

<h2>Find your municipality</h2>
<DkSearch />

<div class="tiles four">
	{#each levels as l (l)}
		<div class="tile {l}"><b>{num(c[`status_${l}`] ?? 0)}</b><span>{DK_TITLE[l].toLowerCase()}</span></div>
	{/each}
</div>
<p class="note">
	Out of {num(c.waterworks)} waterworks. {num(c.plants_without_samples)} further registered public water plants have no
	drinking-water test on record; most are well fields (<span lang="da">kildepladser</span>) whose water is tested at the
	waterworks they feed.
</p>

<h2>All municipalities</h2>
<label class="filter">Region
	<select bind:value={region}>
		<option value="">All regions</option>
		{#each regions as r (r)}<option value={r}>{r}</option>{/each}
	</select>
</label>
<table class="munis">
	<thead>
		<tr><th>Municipality</th><th class="n">Waterworks</th><th class="n" title={DK_TITLE.act}><StatusIcon tone="act" size={15} /></th><th class="n" title={DK_TITLE.watch}><StatusIcon tone="watch" size={15} /></th><th class="n" title={DK_TITLE.ok}><StatusIcon tone="ok" size={15} /></th><th class="n" title={DK_TITLE.unknown}><StatusIcon tone="unknown" size={15} /></th></tr>
	</thead>
	<tbody>
		{#each munis as x (x.code)}
			<tr>
				<td><a href="/dk/municipality/{x.code}">{x.name}</a> <span class="meta">{x.region ?? ''}</span></td>
				<td class="n">{x.n}</td><td class="n">{x.act || ''}</td><td class="n">{x.watch || ''}</td><td class="n">{x.ok || ''}</td><td class="n">{x.unknown || ''}</td>
			</tr>
		{/each}
	</tbody>
</table>
<p class="note">Counts are of waterworks standing in each municipality, not a ranking. A municipality with no waterworks listed gets its water from neighbouring ones.</p>

<style>
	.levels { list-style: none; padding: 0; display: flex; flex-wrap: wrap; gap: 6px 18px; margin: 6px 0; }
	.levels li { display: flex; align-items: center; gap: 6px; margin: 0 !important; }
	.tiles.four { grid-template-columns: repeat(4, 1fr); }
	@media (max-width: 560px) { .tiles.four { grid-template-columns: 1fr 1fr; } }
	.tile.unknown b { color: var(--unknown); }
	.munis { width: 100%; border-collapse: collapse; font-size: 14px; }
	.munis td, .munis th { padding: 5px 6px; border-bottom: 1px solid var(--line); text-align: left; }
	.munis .n { text-align: right; width: 3.5em; }
	.munis th.n :global(svg) { display: inline-block; }
	.filter { display: inline-flex; gap: 8px; align-items: center; font-size: 14px; margin-bottom: 8px; }
</style>
