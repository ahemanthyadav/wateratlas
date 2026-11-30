<script lang="ts">
	import StatusBanner from '$lib/components/StatusBanner.svelte';
	import { dataUrl } from '$lib/data';
	import { num, plural } from '$lib/format';
	import {
		date, GROUP_ORDER, limit, month, MOENV_DATA, MOENV_WATER, plantKind, pname, result,
		STANDARDS, TAIPEI_WATER, TWC, twVerdict
	} from '$lib/intl/tw';
	import TwCard from '$lib/intl/tw/TwCard.svelte';

	let { data } = $props();
	const t = $derived(data.town);
	const m = $derived(data.tw);
	// The window, or the start of the data when that is later.
	const since = $derived(month(m.window_start > m.first_date ? m.window_start : m.first_date));
	const recent = $derived(month(m.recent_start));
	const v = $derived(twVerdict(t, since, recent, m.pfas_from));
	const cards = $derived(new Map((t.cards ?? []).map((c) => [c.grp, c])));
	// Most serious first, untested last; within a level keep the fixed group order.
	const RANK = { act: 0, watch: 1, ok: 2, unknown: 3 } as const;
	const groups = $derived(
		[...GROUP_ORDER].sort((a, b) => RANK[cards.get(a)?.state ?? 'unknown'] - RANK[cards.get(b)?.state ?? 'unknown'])
	);
	const failed = $derived(t.failed ?? []);
	const healthFails = $derived(failed.filter((f) => f.cls !== 'indicator'));
	const indFails = $derived(failed.filter((f) => f.cls === 'indicator'));
</script>

<svelte:head>
	<title>{t.name_en}, {t.county_en} tap water ({t.county}{t.name}) · Taiwan · Water Atlas</title>
	<meta name="description" content="{t.name_en}, {t.county_en}: {v.title.toLowerCase()}. Official monthly tap-water inspection results for lead, bacteria, nitrate, arsenic and more." />
</svelte:head>

<p class="crumbs">
	<a href="/international">Countries</a> › <a href="/tw">Taiwan</a> › {t.county_en} <span lang="zh-Hant">{t.county}</span>
</p>

<p class="eyebrow">Township report</p>
<h1>{t.name_en} <span class="zh" lang="zh-Hant">{t.name}</span></h1>
<p class="sub">
	{t.county_en} (<span lang="zh-Hant">{t.county}</span>) · township code {t.id}
	{#if t.n_samples}<br />{num(t.n_samples)} official tap samples since {since} at {num(t.n_points ?? 0)} {plural(t.n_points ?? 0, 'sampling point')}, supplied by {num(t.n_plants ?? 0)} {plural(t.n_plants ?? 0, 'plant')}{/if}
</p>
{#if t.plants?.length}
	<p class="serves">
		Supplied by {#each t.plants.slice(0, 6) as p, i (p.name)}{i ? ', ' : ''}<span lang="zh-Hant">{p.name}</span>{#if plantKind(p.name)} <span class="meta">({plantKind(p.name)})</span>{/if}{/each}{#if t.plants.length > 6} and {t.plants.length - 6} more{/if}, as recorded with the samples.
	</p>
{/if}

<StatusBanner verdict={v} />
<p class="note">A test result, not a legal violation. Data through {date(m.data_through)}{t.last_sample ? `; latest sample from this township on ${date(t.last_sample)}` : ''}.</p>

<h2 id="quality">What’s in the water</h2>
<p class="note">Each card shows the latest official result for one group of parameters in this township and the legal standard it is compared with, as printed in the Ministry’s data. “Not tested” is not the same as “below the limit”.</p>
<div class="grid">
	{#each groups as g (g)}<TwCard grp={g} card={cards.get(g)} {since} {recent} pfasFrom={m.pfas_from} />{/each}
</div>

<section class="actions">
	<h2 id="actions">What you can do</h2>
	<ul>
		<li><b>Ask your water supplier.</b> Most of Taiwan is supplied by the <a href={TWC} target="_blank" rel="noopener">Taiwan Water Corporation</a> (<span lang="zh-Hant">台灣自來水公司</span>), Taipei City and parts of New Taipei by the <a href={TAIPEI_WATER} target="_blank" rel="noopener">Taipei Water Department</a> (<span lang="zh-Hant">臺北自來水事業處</span>), and Kinmen and Matsu by their county waterworks. The supplier can explain a result and what is being done about it.</li>
		<li><b>Read the official results.</b> The Ministry of Environment publishes every inspection result as <a href={MOENV_DATA} target="_blank" rel="noopener">open data (DWS_P_28)</a>, and its <a href={MOENV_WATER} target="_blank" rel="noopener">water pages</a> explain the standards. The legal limits are in the <a href={STANDARDS} target="_blank" rel="noopener">Drinking Water Quality Standards</a>.</li>
		<li><b>Contact the local environmental agency.</b> The {t.county_en} environmental protection bureau (<span lang="zh-Hant">{t.county}環境保護局</span>) takes these samples and follows up failures.</li>
		<li><b>Ask about lead in your building.</b> Lead at the tap usually comes from a building’s own pipes and fittings, which these samples do not describe. Your building manager or water supplier can tell you more.</li>
	</ul>
</section>

<h2>More about this township</h2>

<details class="section" open={healthFails.length > 0}>
	<summary>Samples outside a health-based standard <small>{healthFails.length ? `${healthFails.length} since ${since}` : `none since ${since}`}</small></summary>
	<div class="inner">
		{#if healthFails.length}
			<table>
				<thead><tr><th>Date</th><th>Supplied by</th><th>Parameter</th><th class="n">Result</th><th>Standard</th><th></th></tr></thead>
				<tbody>
					{#each healthFails as f, i (i)}
						<tr><td>{date(f.date)}</td><td lang="zh-Hant">{f.plant}</td><td>{pname(f.name, f.item)}</td><td class="n">{result(f.rq, f.unit)}</td><td>{limit(f.lim, f.unit)}</td>
							<td>{#if f.open}<b>latest result</b>{:else if f.cls === 'pfas'}standard applies from {month(m.pfas_from)}{:else}later samples passed{/if}</td></tr>
					{/each}
				</tbody>
			</table>
		{:else}
			<p>Every health-based result since {since} met its standard.</p>
		{/if}
		{#if t.n_flag_only}<p class="note">The Ministry also marked {t.n_flag_only} sample(s) as failing without the failing result being in the published rows{t.last_flag_only ? ` (latest ${date(t.last_flag_only)})` : ''}.</p>{/if}
	</div>
</details>

<details class="section">
	<summary>Indicators outside their standard <small>{indFails.length ? `${indFails.length} since ${since}` : 'none'}</small></summary>
	<div class="inner">
		<p class="note">Indicators (turbidity, colour, free chlorine, pH, iron, manganese, aluminium, dissolved solids and similar) concern taste, appearance or how well treatment works. They affect the bottom line only when outside the standard since {recent}, and then only as “worth knowing”.</p>
		{#if indFails.length}
			<table>
				<thead><tr><th>Date</th><th>Supplied by</th><th>Parameter</th><th class="n">Result</th><th>Standard</th></tr></thead>
				<tbody>
					{#each indFails as f, i (i)}
						<tr><td>{date(f.date)}</td><td lang="zh-Hant">{f.plant}</td><td>{pname(f.name, f.item)}</td><td class="n">{result(f.rq, f.unit)}</td><td>{limit(f.lim, f.unit)}</td></tr>
					{/each}
				</tbody>
			</table>
		{/if}
	</div>
</details>

<details class="section">
	<summary>Supplying plants <small>{t.plants?.length ?? 0}</small></summary>
	<div class="inner">
		{#if t.plants?.length}
			<table>
				<thead><tr><th>Plant or station</th><th class="n">Samples</th><th>First</th><th>Latest</th><th class="n">Health-based failures</th></tr></thead>
				<tbody>
					{#each t.plants as p (p.name)}
						<tr><td><span lang="zh-Hant">{p.name}</span>{#if plantKind(p.name)} <span class="meta">{plantKind(p.name)}</span>{/if}</td><td class="n">{num(p.n)}</td><td>{date(p.first)}</td><td>{date(p.last)}</td><td class="n">{num(p.n_over ?? 0)}{#if p.n_open} <b>(latest failed)</b>{/if}</td></tr>
					{/each}
				</tbody>
			</table>
			<p class="note">Plant names are as the local agency recorded them. A plant can supply several townships; its results here are only the samples taken in this township.</p>
		{:else}
			<p>No samples since {since}.</p>
		{/if}
	</div>
</details>

<details class="section">
	<summary>About this record</summary>
	<div class="inner">
		<dl class="facts">
			<dt>Township</dt><dd>{t.name_en} (<span lang="zh-Hant">{t.name}</span>), code {t.id}</dd>
			<dt>County or city</dt><dd>{t.county_en} (<span lang="zh-Hant">{t.county}</span>)</dd>
			{#if t.n_samples}<dt>Samples</dt><dd>{num(t.n_samples)} from {date(t.first_sample)} to {date(t.last_sample)}</dd>{/if}
			{#if t.n_points}<dt>Sampling points</dt><dd>{num(t.n_points)} (addresses are in the Ministry’s data and not shown here)</dd>{/if}
		</dl>
	</div>
</details>

<p class="note" style="margin-top:22px">
	Source: Ministry of Environment (環境部), monthly tap-water inspection results DWS_P_28 (Open Government Data License v1.0).
	<a href={dataUrl(`intl/tw/township/${t.id}.json`)}>This record as JSON</a> ·
	<a href="/tw">How the bottom line is decided</a> ·
	<a href="/corrections">Report an error</a>
</p>

<style>
	.zh { font-weight: 400; color: var(--muted); font-size: 0.7em; }
	.grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(215px, 1fr)); gap: 10px; margin: 10px 0 4px; }
	.serves { font-size: 14px; }
	.actions ul { list-style: none; padding: 0; margin: 0; display: grid; gap: 8px; }
	.actions li { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); padding: 12px 14px; font-size: 14.5px; }
	table { font-size: 13.5px; }
</style>
