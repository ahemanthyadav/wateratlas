<script lang="ts">
	import StatusBanner from '$lib/components/StatusBanner.svelte';
	import { dataUrl } from '$lib/data';
	import { num, plural } from '$lib/format';
	import {
		CATEGORY_HELP, caVerdict, date, fy, GROUP_ORDER, limit, LINKS, pname, result, tidy
	} from '$lib/intl/ca';
	import CaCard from '$lib/intl/ca/CaCard.svelte';

	let { data } = $props();
	const s = $derived(data.system);
	const m = $derived(data.ca);
	const since = $derived(m.fiscal_years[0]);
	const latest = $derived(m.fiscal_years[m.fiscal_years.length - 1]);
	const v = $derived(caVerdict(s, m));
	const main = $derived(s.municipalities?.find((x) => x.how === 'located') ?? s.municipalities?.[0]);
	const cards = $derived(new Map((s.cards ?? []).map((c) => [c.grp, c])));
	// Most serious first, untested last; within a level keep the fixed group order.
	const RANK = { act: 0, watch: 1, ok: 2, unknown: 3 } as const;
	const groups = $derived(
		[...GROUP_ORDER].sort((a, b) => RANK[cards.get(a)?.state ?? 'unknown'] - RANK[cards.get(b)?.state ?? 'unknown'])
	);
	const failed = $derived(s.failed ?? []);
	const healthFails = $derived(failed.filter((f) => f.health));
	const coliFails = $derived(failed.filter((f) => !f.health));
	const where = $derived(main ? `${main.name}${main.upper_tier ? `, ${main.upper_tier}` : ''}` : '');
	const municipal = $derived(s.category === 'LMRS' || s.category === 'SMRS');
</script>

<svelte:head>
	<title>{s.display_name} · Ontario drinking water · Water Atlas</title>
	<meta name="description" content="{s.display_name}{where ? ` in ${where}` : ''}: {v.title.toLowerCase()}. Ontario test results, adverse incidents, orders and inspections for this drinking-water system." />
</svelte:head>

<p class="crumbs">
	<a href="/international">Countries</a> › <a href="/ca">Canada (Ontario)</a>
	{#if main}{' › '}<a href="/ca/municipality/{main.munid}">{main.name}</a>{/if}
</p>

<p class="eyebrow">Drinking-water system report</p>
<h1>{s.display_name}</h1>
<p class="sub">
	System {s.id} · {s.category_name}{where ? ` · ${where}` : ''}
	{#if s.owner}<br />Owned by {tidy(s.owner)}{/if}
</p>
<p class="note">
	This is {CATEGORY_HELP[s.category] ?? 'a regulated drinking-water system'}.
	{#if s.municipalities?.length}
		{#each s.municipalities as x, i (x.munid)}{i ? '; ' : ''}{x.how === 'located' ? 'Located in' : 'Owned by the municipality of'} <a href="/ca/municipality/{x.munid}">{x.name}</a>{/each}.
		It may also supply neighbouring places.
	{:else}
		The ministry’s files do not say which municipality it is in{s.phu_short ? `; it is in the area of ${tidy(s.phu)}` : ''}.
	{/if}
</p>
{#if !s.current && s.status !== 'unknown'}
	<p class="callout">This system has no test result in {latest}. It may have closed, merged or stopped supplying water, so these records may not describe the water supplied today.</p>
{/if}

<StatusBanner verdict={v} />
<p class="note">Records, not a legal finding about today’s water. Data through {date(m.data_through)}; {num(s.n_results ?? 0)} test results since {since}{s.last_sample ? `, the latest on ${date(s.last_sample)}` : ''}.</p>

<h2 id="quality">What’s in the water</h2>
<p class="note">Each card shows the latest result for one group of parameters and the Ontario standard it is compared with, as printed in the ministry’s file. “No result” is not the same as “below the standard”.</p>
<div class="grid">
	{#each groups as g (g)}<CaCard grp={g} card={cards.get(g)} {since} {latest} />{/each}
</div>

<section class="actions">
	<h2 id="actions">What you can do</h2>
	<ul>
		<li><b>Check current advisories.</b> When a result is over a standard, the <a href={LINKS.phu} target="_blank" rel="noopener">local public health unit</a>{s.phu ? ` (${tidy(s.phu)})` : ''} decides whether to issue a boil-water or drinking-water advisory, and the owner must tell the people it supplies. Ask them whether one is in force.</li>
		<li><b>Ask the owner.</b> {s.owner ? `${tidy(s.owner)} owns` : 'The owner runs'} this system and can explain a result and what is being done about it. Owners must prepare an annual report on the system (<a href="https://www.ontario.ca/laws/regulation/030170" target="_blank" rel="noopener">O. Reg. 170/03</a>, section 11); ask for it.</li>
		<li><b>Lead in your building.</b> Lead at the tap usually comes from a building’s own service line and plumbing. The province explains <a href={LINKS.lead} target="_blank" rel="noopener">flushing and sampling for lead</a>.</li>
		<li><b>How Ontario oversees drinking water.</b> See the province’s <a href={LINKS.drinkingWater} target="_blank" rel="noopener">drinking water pages</a>{#if !municipal} and the <a href={LINKS.nonMunicipal} target="_blank" rel="noopener">rules for non-municipal systems</a>{/if}.</li>
	</ul>
</section>

<h2>More about this system</h2>

<details class="section" open={healthFails.length > 0}>
	<summary>Results over a health-based standard <small>{healthFails.length ? `${healthFails.length}${failed.length >= 60 ? '+' : ''} since ${since}` : `none since ${since}`}</small></summary>
	<div class="inner">
		{#if healthFails.length}
			<table>
				<thead><tr><th>Date</th><th>Parameter</th><th class="n">Result</th><th>Standard</th><th>Where</th><th></th></tr></thead>
				<tbody>
					{#each healthFails as f, i (i)}
						<tr><td>{date(f.date)}</td><td>{pname(f.name)}</td><td class="n">{result(f.rq, f.unit)}</td><td>{limit(f.lim)}</td>
							<td class="meta">{f.plumbing ? 'household or building tap' : (f.sample_type ?? '').toLowerCase()}</td>
							<td>{#if f.open}<b>latest result</b>{/if}</td></tr>
					{/each}
				</tbody>
			</table>
		{:else}
			<p>Every health-based result since {since} met Ontario’s standard.</p>
		{/if}
		{#if s.plumbing_lead}
			<p class="note">Lead from household or building taps: {s.plumbing_lead.n_over_window ?? 0} of {num(s.plumbing_lead.n_window)} samples since {since} over 10 µg/L; in {fy(s.plumbing_lead.fy)}, {s.plumbing_lead.n_over ?? 0} of {s.plumbing_lead.n}.</p>
		{/if}
	</div>
</details>

{#if coliFails.length}
	<details class="section">
		<summary>Total coliform found <small>{s.n_coliform} since {since}</small></summary>
		<div class="inner">
			<table>
				<thead><tr><th>Date</th><th class="n">Result</th><th>Where</th></tr></thead>
				<tbody>
					{#each coliFails as f, i (i)}<tr><td>{date(f.date)}</td><td class="n">{result(f.rq, f.unit)}</td><td class="meta">{(f.sample_type ?? '').toLowerCase()}</td></tr>{/each}
				</tbody>
			</table>
		</div>
	</details>
{/if}

<details class="section" open={!!s.n_orders || !!s.n_convictions}>
	<summary>Orders and convictions <small>{(s.n_orders ?? 0) + (s.n_convictions ?? 0) ? `${s.n_orders ?? 0} ${plural(s.n_orders ?? 0, 'order')}, ${s.n_convictions ?? 0} ${plural(s.n_convictions ?? 0, 'conviction')}` : 'none'}</small></summary>
	<div class="inner">
		{#if !s.orders?.length && !s.convictions?.length}
			<p>No order or conviction since {since} is in the published data.</p>
		{/if}
		{#each s.orders ?? [] as o, i (i)}
			<div class="rec">
				<p><b>{o.type ?? 'Order'}</b>{o.directors ? ' (Director’s order)' : ''}, issued {date(o.date)}{o.status ? ` · status: ${o.status.toLowerCase()}` : ''}</p>
				{#if o.summary}<p class="small">{o.summary}</p>{/if}
			</div>
		{/each}
		{#each s.convictions ?? [] as c, i (i)}
			<div class="rec">
				<p><b>Conviction</b>{c.date ? ` on ${date(c.date)}` : ''}{c.fine ? ` · fine $${num(c.fine)}` : ''}</p>
				{#if c.synopsis}<p class="small">{c.synopsis}</p>{/if}
			</div>
		{/each}
		<p class="note">An order requires the owner to correct something the ministry found; the file does not say when it was complied with. Convictions are matched to this system by its name.</p>
	</div>
</details>

<details class="section">
	<summary>Adverse water quality incidents <small>{s.n_awqi ? `${s.n_awqi} since ${since}` : 'none'}</small></summary>
	<div class="inner">
		<p class="note">Systems must report adverse results and events (a result over a standard, low disinfectant, pressure loss, a main break, sodium above the reporting level …) to the ministry and the public health unit. Most are about the running of the system and do not change the bottom line; boil-water advisories reported this way do.</p>
		{#if s.awqis?.length}
			<table>
				<thead><tr><th>Date</th><th>What</th><th>Resolved</th></tr></thead>
				<tbody>
					{#each s.awqis as a, i (i)}<tr><td>{date(a.date)}</td><td>{a.bwa ? 'Boil-water advisory' : pname(a.param) || '–'}</td><td>{a.resolved ? date(a.resolved) : 'not recorded'}</td></tr>{/each}
				</tbody>
			</table>
		{/if}
	</div>
</details>

<details class="section">
	<summary>Inspections <small>{s.inspections?.length ? `${s.inspections.length} since ${since}` : 'none in the data'}</small></summary>
	<div class="inner">
		{#if s.inspections?.length}
			<table>
				<thead><tr><th>Fiscal year</th><th>Closed</th><th>Type</th><th class="n">Rating</th><th class="n">Deficiencies</th></tr></thead>
				<tbody>
					{#each s.inspections as x, i (i)}<tr><td>{fy(x.fy)}</td><td>{date(x.date)}</td><td>{x.type ?? ''}</td><td class="n">{x.rating != null ? `${Math.round(x.rating * 1000) / 10}%` : '–'}</td><td class="n">{x.deficiencies ?? '–'}</td></tr>{/each}
				</tbody>
			</table>
			<p class="note">The ministry rates inspections of municipal residential systems as a percentage; other systems get a count of confirmed deficiencies only. Ratings are not part of the bottom line.</p>
		{:else}
			<p>No inspection of this system since {since} is in the published data.</p>
		{/if}
	</div>
</details>

<details class="section">
	<summary>About this record</summary>
	<div class="inner">
		<dl class="facts">
			<dt>System number</dt><dd>{s.id}</dd>
			<dt>Category</dt><dd>{s.category_name} ({s.category})</dd>
			{#if s.owner}<dt>Owner</dt><dd>{tidy(s.owner)}</dd>{/if}
			{#if s.phu}<dt>Public health unit</dt><dd>{tidy(s.phu)}</dd>{/if}
			<dt>Test results</dt><dd>{num(s.n_results ?? 0)}{#if s.first_sample} from {date(s.first_sample)} to {date(s.last_sample)}{/if}</dd>
		</dl>
	</div>
</details>

<p class="note" style="margin-top:22px">
	Source: Ontario Ministry of the Environment, Conservation and Parks, Drinking Water Quality and Enforcement (Open Government Licence – Ontario).
	<a href={dataUrl(`intl/ca/system/${s.id}.json`)}>This record as JSON</a> ·
	<a href="/ca#bottom-line">How the bottom line is decided</a> ·
	<a href="/corrections">Report an error</a>
</p>

<style>
	.grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(215px, 1fr)); gap: 10px; margin: 10px 0 4px; }
	.actions ul { list-style: none; padding: 0; margin: 0; display: grid; gap: 8px; }
	.actions li { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); padding: 12px 14px; font-size: 14.5px; }
	.rec { border-top: 1px solid var(--line); padding: 8px 0; }
	.rec p { margin: 0; }
	.small { font-size: 13px; color: var(--muted); margin-top: 4px !important; }
	table { font-size: 13.5px; }
</style>
