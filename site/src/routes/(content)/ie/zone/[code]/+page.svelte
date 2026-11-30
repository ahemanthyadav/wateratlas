<script lang="ts">
	import StatusBanner from '$lib/components/StatusBanner.svelte';
	import StatusIcon from '$lib/components/StatusIcon.svelte';
	import { dataUrl } from '$lib/data';
	import { num } from '$lib/format';
	import { amount, dateIe, groupState, GROUPS, LINKS, RAL_GROUP, RAL_REASONS, verdict, type Group } from '$lib/intl/ie';
	import GroupCard from '$lib/intl/ie/GroupCard.svelte';

	let { data } = $props();
	const z = $derived(data.zone);
	const m = $derived(data.ie);
	const v = $derived(verdict(z, m));
	const ORDER = { act: 0, watch: 1, ok: 2, unknown: 3 } as const;
	// With results: every group, most serious first. Without: only groups the RAL names.
	const groups = $derived.by(() => {
		const all = m.groups.filter((g): g is Group => g in GROUPS);
		const shown = m.results_loaded ? all : all.filter((g) => (z.ral?.reasons ?? []).some((r) => RAL_GROUP[r] === g));
		return [...shown].sort((a, b) => ORDER[groupState(z, a)] - ORDER[groupState(z, b)]);
	});
	const treatment = $derived((z.ral?.reasons ?? []).filter((r) => !RAL_GROUP[r]));
	const leadOver = $derived((z.params ?? []).some((p) => p.group === 'lead' && p.n_over));
	const params = $derived(z.params ?? []);
	const since = $derived(m.window_start?.slice(0, 4));
</script>

<svelte:head>
	<title>{z.name} water supply · {z.la} · Ireland · Water Atlas</title>
	<meta name="description" content="{z.name} public water supply zone ({z.la}): {v.title.toLowerCase()}. Serves {num(z.pop)} people. EPA Remedial Action List status and test results." />
</svelte:head>

<p class="crumbs"><a href="/ie">Ireland</a> › <a href="/ie/county/{z.la_slug}">{z.la}</a></p>

<p class="eyebrow">Public water supply zone</p>
<h1>{z.name}</h1>
<p class="sub">Serves {num(z.pop)} people · {z.la}{z.county !== z.la ? `, County ${z.county}` : ''} · Run by Uisce Éireann</p>

<StatusBanner verdict={v} />
<p class="note">A failed test is a finding, not a legal violation. <a href="/ie#bottom-line">How the bottom line is decided</a>.</p>

<h2>What’s in the water</h2>
{#if !m.results_loaded}
	<div class="callout">
		The EPA’s test results are not in this build yet, so this page cannot say what was tested or what passed.
		Uisce Éireann publishes this zone’s results on <a href={LINKS.results} rel="noopener" target="_blank">its results search</a>.
	</div>
{:else}
	<p class="note">Each card covers one group of parameters, from the EPA’s regulatory results since {since}. Limits are Ireland’s legal limits as given in the EPA data.</p>
{/if}
{#if groups.length || treatment.length}
	<div class="grid">
		{#each groups as g (g)}<GroupCard zone={z} group={g} meta={m} />{/each}
		{#if treatment.length}
			<article class="card act">
				<header><StatusIcon tone="act" size={22} /><h3>Treatment</h3></header>
				<p class="small">How the water is treated and how the plant is run</p>
				{#each treatment as r (r)}<p class="line"><b>Remedial Action List:</b> {RAL_REASONS[r]}.</p>{/each}
			</article>
		{/if}
	</div>
{/if}

<h2>What you can do</h2>
<ul>
	<li>Check for a boil water or do-not-consume notice on <a href={LINKS.notices} rel="noopener" target="_blank">Uisce Éireann’s supply and service updates</a>. A notice in force is what to follow; this page does not show notices.</li>
	<li>See every recent result for this zone in <a href={LINKS.results} rel="noopener" target="_blank">Uisce Éireann’s water quality results</a>.</li>
	{#if z.ral}<li>Read the EPA’s <a href={LINKS.ral} rel="noopener" target="_blank">Remedial Action List</a> page for what being listed means and how a supply comes off the list.</li>{/if}
	{#if leadOver}
		<li>Lead: read <a href={LINKS.lead} rel="noopener" target="_blank">Uisce Éireann’s lead advice</a> and the <a href={LINKS.hseLead} rel="noopener" target="_blank">HSE’s guidance on lead in drinking water</a>.</li>
	{/if}
	<li>General guidance from the regulator: <a href={LINKS.epa} rel="noopener" target="_blank">EPA, drinking water and you</a>.</li>
</ul>

<h2>More about this zone</h2>

{#if z.ral}
	<details class="section" open>
		<summary>Remedial Action List entry</summary>
		<div class="inner">
			<dl class="facts">
				<dt>Listed as</dt><dd>{z.ral.name ?? z.name}</dd>
				<dt>Why</dt><dd>{(z.ral.reasons ?? []).map((r) => RAL_REASONS[r]).join('; ')}</dd>
				<dt>Action programme</dt><dd>{z.ral.action ?? 'Not stated'}</dd>
				<dt>Due</dt><dd>{z.ral.due ?? 'Not stated'}</dd>
				{#if z.ral.pop}<dt>People (EPA)</dt><dd>{num(z.ral.pop)}</dd>{/if}
			</dl>
			<p class="note">From the EPA’s {m.ral_list ?? 'latest'} list (CC BY 4.0).</p>
		</div>
	</details>
{/if}

{#if params.length}
	<details class="section">
		<summary>Every parameter tested <small>{params.length} since {since}</small></summary>
		<div class="inner">
			<table>
				<thead><tr><th>Parameter</th><th class="n">Dates tested</th><th class="n">Failed</th><th>Latest failure</th><th>Highest failing</th><th>Limit</th></tr></thead>
				<tbody>
					{#each params as p (p.parameter)}
						<tr class:bad={p.n_over}>
							<td><StatusIcon tone={p.state} size={13} /> {p.parameter}{#if !p.health} <span class="meta">(indicator)</span>{/if}</td>
							<td class="n">{p.n}</td>
							<td class="n">{p.n_over ?? 0}</td>
							<td>{p.last_over ? dateIe(p.last_over) : '–'}</td>
							<td>{p.worst != null ? `${amount(p.worst, p.unit)} (${dateIe(p.worst_date)})` : '–'}</td>
							<td>{p.limit != null ? amount(p.limit, p.unit) : '–'}</td>
						</tr>
					{/each}
				</tbody>
			</table>
			<p class="note">“Dates tested” counts sampling dates; several samples on one day count once. Summaries derived from the EPA’s monitoring results; the sample-level data is on SAFER-Data.</p>
		</div>
	</details>
{/if}

<details class="section">
	<summary>Zone details</summary>
	<div class="inner">
		<dl class="facts">
			<dt>Zone code</dt><dd>{z.code} <span class="meta">(EPA EDEN code)</span></dd>
			<dt>Local authority area</dt><dd><a href="/ie/county/{z.la_slug}">{z.la}</a></dd>
			{#if z.wrz}<dt>Water resource zone</dt><dd>{z.wrz}</dd>{/if}
			<dt>Population</dt><dd>{num(z.pop)}{#if m.pop_asof} <span class="meta">(Uisce Éireann, {dateIe(m.pop_asof)})</span>{/if}</dd>
			{#if z.n_days}<dt>EPA results</dt><dd>{dateIe(z.first)} to {dateIe(z.last)}</dd>{/if}
		</dl>
	</div>
</details>

<p class="note" style="margin-top:22px">
	Sources: Uisce Éireann (zones, CC BY 4.0); EPA (Remedial Action List, CC BY 4.0{m.results_loaded ? '; monitoring results, SAFER-Data, CC BY 4.0' : ''}).
	<a href={dataUrl(`intl/ie/zone/${z.code}.json`)}>This record as JSON</a> ·
	<a href="/ie">About the Ireland section</a> ·
	<a href="/corrections">Report an error</a>
</p>

<style>
	.grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(215px, 1fr)); gap: 10px; margin: 10px 0 4px; }
	.card { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); padding: 14px 15px; border-top: 3px solid var(--act); }
	.card header { display: flex; align-items: center; gap: 8px; }
	.card h3 { margin: 0; font-size: 15.5px; }
	.line { margin: 8px 0 0; font-size: 14px; }
	.small { font-size: 12px; color: var(--muted); margin: 4px 0 0; }
	table { width: 100%; border-collapse: collapse; font-size: 13.5px; }
	th, td { text-align: left; vertical-align: top; padding: 5px 6px; border-bottom: 1px solid var(--line); }
	th { color: var(--muted); font-weight: 600; }
	td :global(svg) { display: inline-block; vertical-align: -2px; }
	.n { text-align: right; }
	tr.bad td:first-child { font-weight: 600; }
</style>
