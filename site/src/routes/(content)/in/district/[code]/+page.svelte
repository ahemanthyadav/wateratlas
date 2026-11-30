<script lang="ts">
	import { LINKS, fmt, pctText, rejectLimit, type DistrictParam, type YearFigure } from '$lib/intl/in';

	let { data } = $props();
	const d = $derived(data.district);
	const india = $derived(data.india);

	const latest = (p: DistrictParam): YearFigure | undefined => p.years?.[0];
	const tested = $derived(d.params.filter((p) => latest(p)));
	const untested = $derived(d.params.filter((p) => !latest(p)));
	const older = (p: DistrictParam) => (p.years ?? []).slice(1);
	const why = (p: DistrictParam) =>
		p.zeros_year
			? `CGWB’s ${p.zeros_year} table prints 0 for every well in ${d.state}, which we treat as not analysed rather than as a clean result`
			: p.map_year
				? `no well in this district has a result in the ${p.map_year} data`
				: 'not in the CGWB data files we could obtain';
	const width = (f: YearFigure) => `${Math.max(f.pct, f.n_over ? 2 : 0)}%`;
	const plural = (n: number, one: string, many = one + 's') => `${n.toLocaleString('en-IN')} ${n === 1 ? one : many}`;
</script>

<svelte:head>
	<title>{d.name}, {d.state}: groundwater quality at monitoring wells · Water Atlas</title>
	<meta name="description" content="Central Ground Water Board monitoring wells in {d.name} district, {d.state}: how many were tested for fluoride, nitrate, uranium and salinity, and how many were above the IS 10500 limits." />
</svelte:head>

<p class="crumbs"><a href="/in">India</a> › <a href="/in#st-{d.state_code}">{d.state}</a></p>
<p class="eyebrow">District · groundwater monitoring</p>
<h1>{d.name}</h1>
<p class="sub">{d.state}</p>

<div class="callout">
	<p><b>Monitoring wells, not tap water.</b> These are wells the Central Ground Water Board samples to study the
		groundwater beneath the district. Nobody’s drinking water was tested for these figures, and they are not a
		statement about any household’s, village’s or water scheme’s water. A well above a limit is a test result, not a
		legal violation; no well above a limit does not mean the water is safe.</p>
</div>

{#if d.wells}
	<p>CGWB reported laboratory results for {plural(d.wells, 'monitoring well')} in {d.name} in {d.wells_year}. Each well was sampled once, before the monsoon.</p>
{:else}
	<p>CGWB reported no monitoring-well results for {d.name} in the data used here.</p>
{/if}

{#if tested.length}
	<h2>What the wells showed</h2>
	{#each tested as p (p.key)}
		{@const f = latest(p)!}
		<section class="box">
			<h3>{p.name}</h3>
			<p class="big">
				<b>{f.n_over} of {plural(f.n_tested, 'well')}</b> above {fmt(rejectLimit(p), p.key)} in {f.year}
				<span class="meta">({pctText(f.pct)})</span>
			</p>
			<div class="bar" aria-hidden="true"><span style:width={width(f)}></span></div>
			<ul class="facts">
				{#if p.permissible != null && f.n_over_acc != null}
					<li>{f.n_over_acc} of {f.n_tested} above the acceptable limit of {fmt(p.acceptable, p.key)}.</li>
				{/if}
				{#if f.max != null}<li>Highest result: {fmt(f.max, p.key)}.</li>{/if}
				{#if f.n_nd}<li>{f.n_nd} below the laboratory’s detection limit.</li>{/if}
				{#if f.state_pct != null}
					<li>Across {d.state}: {pctText(f.state_pct)} of {f.state_n?.toLocaleString('en-IN')} wells above the limit{#if f.india_pct != null}; across India: {pctText(f.india_pct)}{/if}.</li>
				{/if}
				{#each older(p) as o (o.year)}
					<li>In {o.year}: {o.n_over} of {plural(o.n_tested, 'well')} above the limit ({pctText(o.pct)}).</li>
				{/each}
				<li class="meta">IS 10500 limit: {p.permissible != null
					? `acceptable ${fmt(p.acceptable, p.key)}; up to ${fmt(p.permissible, p.key)} only where there is no other source`
					: `${fmt(p.acceptable, p.key)}, no relaxation`}.
					{#if p.map_year && f.year !== p.map_year}The national map uses {p.map_year}; this district has no {p.map_year} result.{/if}</li>
			</ul>
		</section>
	{/each}
{/if}

{#if untested.length}
	<h2>Not tested here</h2>
	<p>Not tested is not the same as below the limit.</p>
	<ul>
		{#each untested as p (p.key)}<li><b>{p.name}</b>: {why(p)}.</li>{/each}
	</ul>
{/if}

<h2>What the limits mean</h2>
<p>
	India’s drinking-water standard, IS 10500:2012, sets an <em>acceptable limit</em> for each substance and, for some, a
	higher <em>permissible limit in the absence of an alternate source</em>. In the standard’s words, values above the
	acceptable limit “render the water not suitable, but still may be tolerated in the absence of an alternative source”
	up to the permissible limit, “above which the sources will have to be rejected”. For arsenic, nitrate, uranium and
	iron there is no relaxation. The counts above use the higher of the two limits; for fluoride and salinity the
	acceptable-limit count is shown too.
</p>
<p>
	For what these substances can do to health, rely on the national authorities linked below rather than on this page.
</p>

<h2>What you can do</h2>
<ul>
	<li>If your household drinks from its own well, borewell or handpump, have that water tested. States have opened
		their water-quality laboratories to the public for testing at a nominal fee
		(<a href={LINKS.labs} rel="external">Ministry of Jal Shakti</a>).</li>
	<li>For piped and village supplies, look up the latest test results for your village on the
		<a href={LINKS.jjmVillage} rel="external">Jal Jeevan Mission’s village page</a>, and ask your gram panchayat or your
		state’s drinking-water department (often the Public Health Engineering Department) what they found.</li>
	<li>Read CGWB’s <a href={LINKS.cgwb} rel="external">groundwater quality reports</a>, including the yearly national report
		and state reports.</li>
	<li>See the standard itself: <a href={LINKS.bis} rel="external">IS 10500:2012, Bureau of Indian Standards</a>.</li>
</ul>

<h2>About these figures</h2>
<ul class="meta-list">
	<li>Wells are placed in districts by their coordinates on Survey of India’s district map. CGWB often prints the older,
		larger district a well used to belong to; the map position decides here.</li>
	<li>A well counts as tested only if the published table has a laboratory result for it. Blank cells are “not tested”.
		Where a state’s whole column is printed as zero (for example uranium in several states in 2022), it is treated as
		not analysed, because CGWB’s own reports find uranium above the limit in those states.</li>
	<li>Source: Central Ground Water Board, Ministry of Jal Shakti, Government of India
		(<a href={india.sources[0].url} rel="external">Ground Water Quality Data</a>; {india.sources[0].licence}).
		District boundary: Survey of India via the National Water Data Portal. LGD district code {d.code}.</li>
</ul>

<style>
	.box h3 { margin-top: 0; }
	.big { font-size: 17px; margin-bottom: 6px; }
	.bar { height: 8px; background: var(--track); border-radius: 999px; overflow: hidden; margin-bottom: 10px; }
	.bar span { display: block; height: 100%; background: #ea7a3a; }
	.facts { margin: 0; padding-left: 18px; font-size: 14.5px; }
	.meta-list { font-size: 14px; color: var(--muted); }
</style>
