<script lang="ts">
	import StatusBanner from '$lib/components/StatusBanner.svelte';
	import { dataUrl } from '$lib/data';
	import { num } from '$lib/format';
	import { CARD_ORDER, date, LINKS, resultShort, siVerdict, zoneName, type SiCardKey } from '$lib/intl/si';
	import SiCard from '$lib/intl/si/SiCard.svelte';

	let { data } = $props();
	const z = $derived(data.zone);
	const m = $derived(data.si);
	const since = $derived(date(m.window_start));
	const name = $derived(zoneName(z.name));
	const v = $derived(siVerdict(z, since));
	const cards = $derived(new Map((z.cards ?? []).map((c) => [c.card, c])));
	// Most serious first, untested last; within a level keep the fixed order.
	const RANK = { act: 0, watch: 1, ok: 2, info: 3, unknown: 4 } as const;
	const keys = $derived(
		[...CARD_ORDER].sort((a: SiCardKey, b: SiCardKey) => RANK[cards.get(a)?.state ?? 'unknown'] - RANK[cards.get(b)?.state ?? 'unknown'])
	);
	const failed = $derived(z.failed ?? []);
	const where = $derived([z.nuts_name, z.region_name && `NIJZ ${z.region_name}`].filter(Boolean).join(' · '));
</script>

<svelte:head>
	<title>{name} supply zone tap water · Slovenia · Water Atlas</title>
	<meta name="description" content="{name} supply zone{z.operator ? `, run by ${z.operator}` : ''}: {v.title.toLowerCase()}. State monitoring results for E. coli, lead, PFAS, nitrate, arsenic and pesticides." />
</svelte:head>

<p class="crumbs">
	<a href="/international">Countries</a> › <a href="/si">Slovenia</a>{#if z.nuts_name} › {z.nuts_name}{/if}
</p>

<p class="eyebrow">Supply zone report</p>
<h1>{name}</h1>
<p class="sub">
	Supply zone (<span lang="sl">oskrbovalno območje</span>) {z.id}{z.system && z.system !== z.name ? ` in the ${zoneName(z.system)} system` : ''}{where ? ` · ${where}` : ''}
	{#if z.operator}<br />Operator (<span lang="sl">upravljavec</span>): {z.operator}{/if}
	{#if z.users}<br />About {num(z.users)} users, as reported in the monitoring files{/if}
</p>
{#if z.replaced_by}
	<p class="callout">This zone number has no sample since {since} (last sample {date(z.last_sample)}). A zone with the same name and operator appears under a new number: see <a href="/si/zone/{z.replaced_by}">{zoneName(z.replaced_name ?? z.replaced_by)} (zone {z.replaced_by})</a>, which is probably the same area.</p>
{:else if !z.current}
	<p class="callout">No sample from this zone is in the files since {since} (last sample {date(z.last_sample)}). The zone may not have been sampled, or it may have been merged, renumbered or closed.</p>
{/if}

<StatusBanner verdict={v} />
<p class="note">A test result, not a legal violation. Data through {date(m.data_through)}; {num(z.n_samples)} state monitoring {z.n_samples === 1 ? 'sample' : 'samples'} since {since}{z.n_samples ? `, the latest on ${date(z.last_sample)}` : ''}{z.n_nesk ? `; NLZOH marked ${z.n_nesk} of them as not compliant` : ''}.</p>

{#if z.n_samples}
	<h2 id="quality">What’s in the water</h2>
	<p class="note">Each card shows the latest state monitoring result for one group of parameters, with its date and the legal limit in the Drinking Water Decree. “Not tested” is not the same as “below the limit”.</p>
	<div class="grid">
		{#each keys as k (k)}<SiCard key={k} card={cards.get(k)} {since} />{/each}
	</div>
{/if}

<section class="actions">
	<h2 id="actions">What you can do</h2>
	<ul>
		<li><b>Check current notices.</b> If the water must be boiled or should not be drunk, the operator{z.operator ? ` (${z.operator})` : ''} must inform its users; check its web site. NIJZ explains <a href={LINKS.boil} target="_blank" rel="noopener">how to boil water when told to</a>.</li>
		<li><b>Ask the operator.</b> It runs the network, carries out its own far more frequent checks (<span lang="sl">notranji nadzor</span>) and must publish information on water quality for its users. It can explain a result and what is being done about it.</li>
		<li><b>Read the official sources.</b> The state monitoring results are on <a href={LINKS.results} target="_blank" rel="noopener">mpv.si</a>, with notices on <a href={LINKS.notices} target="_blank" rel="noopener">mpv.si/obvestila</a>; NIJZ publishes <a href={LINKS.reports} target="_blank" rel="noopener">yearly drinking-water reports</a> and its <a href={LINKS.nijz} target="_blank" rel="noopener">drinking-water pages</a>.{#if z.region_name} This zone belongs to the NIJZ regional unit {z.region_name} (<a href={LINKS.regions} target="_blank" rel="noopener">contacts</a>).{/if}</li>
		<li><b>Lead in your building.</b> Lead at the tap usually comes from a building’s own pipes, which these samples do not describe. See <a href={LINKS.lead} target="_blank" rel="noopener">NIJZ on lead</a>.</li>
		<li><b>Report a problem.</b> The <a href={LINKS.inspectorate} target="_blank" rel="noopener">Health Inspectorate</a> (<span lang="sl">Zdravstveni inšpektorat</span>) supervises operators.</li>
	</ul>
</section>

<h2>More about this zone</h2>

<details class="section" open={failed.some((f) => f.cls === 'health')}>
	<summary>Results over a limit <small>{z.n_failed ? `${z.n_failed} since ${since}` : `none since ${since}`}</small></summary>
	<div class="inner">
		{#if failed.length}
			<table>
				<thead><tr><th>Date</th><th>Parameter</th><th class="n">Result</th><th>Limit</th><th>Kind</th></tr></thead>
				<tbody>
					{#each failed as f, i (i)}
						<tr><td>{date(f.date)}</td><td>{f.name}</td><td class="n">{resultShort(f.q, f.value, f.unit)}</td><td>{f.lim}</td>
							<td>{f.cls === 'health' ? 'health-based' : 'indicator'}{#if f.open}, <b>latest result</b>{:else if f.accepted}, sample marked compliant{/if}</td></tr>
					{/each}
				</tbody>
			</table>
			{#if (z.n_failed ?? 0) > failed.length}<p class="note">Showing the most recent {failed.length} of {num(z.n_failed ?? 0)}.</p>{/if}
		{:else if z.n_samples}
			<p>Every result with a numeric limit met it since {since}.</p>
		{:else}
			<p>No samples since {since}.</p>
		{/if}
		{#if z.n_flag_only}<p class="note">NLZOH also marked {z.n_flag_only} recent {z.n_flag_only === 1 ? 'sample' : 'samples'} as not compliant without a value over a numeric limit in the file{z.last_flag_only ? ` (latest ${date(z.last_flag_only)})` : ''}; the reason can be taste, smell, colour or an unusual colony count, which have no numeric limit.</p>{/if}
		<p class="note">Indicator parameters (Annex 1, part C) are not health limits: they flag water that may be unpleasant, or a source, plant or network that is not working as it should. Only indicator bacteria in the last 12 months affect the bottom line.</p>
	</div>
</details>

{#if z.indicators?.length}
	<details class="section">
		<summary>Indicators and appearance <small>latest results</small></summary>
		<div class="inner">
			<table>
				<thead><tr><th>Parameter</th><th class="n">Latest</th><th>Date</th><th>Limit</th><th class="n">Over since {m.window_start.slice(0, 4)}</th></tr></thead>
				<tbody>
					{#each z.indicators as r (r.name)}
						<tr><td>{r.name}</td><td class="n">{resultShort(r.q, r.value, r.unit)}</td><td>{date(r.date)}</td><td>{r.lim ?? '–'}</td><td class="n">{r.cls === 'indicator' ? `${r.n_over ?? 0} of ${r.n}` : '–'}</td></tr>
					{/each}
				</tbody>
			</table>
		</div>
	</details>
{/if}

<details class="section">
	<summary>About this record</summary>
	<div class="inner">
		<dl class="facts">
			<dt>Zone number</dt><dd>{z.id} <span class="meta">(OO ID in the monitoring files)</span></dd>
			{#if z.system}<dt>Supply system</dt><dd>{z.system} <span class="meta">(<span lang="sl">vodovod</span>)</span></dd>{/if}
			{#if z.operator}<dt>Operator</dt><dd>{z.operator}</dd>{/if}
			{#if z.source}<dt>Water source</dt><dd lang="sl">{z.source}</dd>{/if}
			{#if z.treatment}<dt>Treatment</dt><dd lang="sl">{z.treatment}</dd>{/if}
			{#if z.nuts_name}<dt>Statistical region</dt><dd>{z.nuts_name} ({z.nuts})</dd>{/if}
			<dt>Samples</dt><dd>{num(z.n_samples)} since {since}{z.first_sample ? ` (first ${date(z.first_sample)})` : ''}; {num(z.n_samples_all)} since {z.first_year}</dd>
			{#if z.years?.length}<dt>By year</dt><dd>{#each z.years as y, i (y.year)}{i ? ' · ' : ''}{y.year}: {y.n}{#if y.n_nesk} ({y.n_nesk} not compliant){/if}{/each}</dd>{/if}
		</dl>
		<p class="note">Source type and treatment are given in Slovenian as in the files. The zone’s map point is the average position of its sampling points, rounded to about 1 km; sampling points themselves are not published here.</p>
	</div>
</details>

<p class="note" style="margin-top:22px">
	Source: NIJZ and NLZOH, Monitoring pitne vode (mpv.si); reused with attribution, summarised per zone by Water Atlas.
	<a href={dataUrl(`intl/si/zone/${z.id}.json`)}>This summary as JSON</a> ·
	<a href="/si">How the bottom line is decided</a> ·
	<a href="/corrections">Report an error</a>
</p>

<style>
	.grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(215px, 1fr)); gap: 10px; margin: 10px 0 4px; }
	.actions ul { list-style: none; padding: 0; margin: 0; display: grid; gap: 8px; }
	.actions li { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); padding: 12px 14px; font-size: 14.5px; }
	table { font-size: 13.5px; }
</style>
