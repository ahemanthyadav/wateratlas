<script lang="ts">
	import StatusBanner from '$lib/components/StatusBanner.svelte';
	import { dataUrl } from '$lib/data';
	import { num } from '$lib/format';
	import {
		date, eeVerdict, GROUP_ORDER, HEALTH_BOARD_WATER, pname, purpose, result, systemUrl
	} from '$lib/intl/ee';
	import EeCard from '$lib/intl/ee/EeCard.svelte';

	let { data } = $props();
	const s = $derived(data.system);
	const sinceYear = $derived(data.ee.window_start.slice(0, 4));
	const v = $derived(eeVerdict(s, sinceYear));
	const cards = $derived(new Map((s.cards ?? []).map((c) => [c.grp, c])));
	// Most serious first, untested last; within a level keep the fixed group order.
	const RANK = { act: 0, watch: 1, ok: 2, unknown: 3 } as const;
	const groups = $derived(
		[...GROUP_ORDER]
			// radioactivity gets a card only where it was measured
			.filter((g) => g !== 'radio' || cards.has('radio'))
			.sort((a, b) => RANK[cards.get(a)?.state ?? 'unknown'] - RANK[cards.get(b)?.state ?? 'unknown'])
	);
	const failed = $derived(s.failed ?? []);
	const healthFails = $derived(failed.filter((f) => f.kind === 'health'));
	const otherFails = $derived(failed.filter((f) => f.kind !== 'health'));
	const where = $derived([s.municipality, s.county].filter((x, i, a) => x && a.indexOf(x) === i).join(', '));
	const approx = $derived(s.loc_kind === 'settlement' || s.loc_kind === 'municipality');
</script>

<svelte:head>
	<title>{s.name} tap water · Estonia · Water Atlas</title>
	<meta name="description" content="{s.name}{where ? `, ${where}` : ''}: {v.title.toLowerCase()}. Health Board drinking-water test results for E. coli, lead, PFAS, nitrate, fluoride and more." />
</svelte:head>

<p class="crumbs">
	<a href="/international">Countries</a> › <a href="/ee">Estonia</a>
	{#if s.county}{' › '}{s.county}{/if}
</p>

<p class="eyebrow">Water system report</p>
<h1>{s.name}</h1>
<p class="sub">
	Water system (<span lang="et">veevärk</span>) {s.id}{where ? ` · ${where}` : ''}
	{#if s.operator}<br />Run by {s.operator}{/if}
	{#if s.consumers}<br />About {num(s.consumers)} consumers{s.m3_day ? `, ${s.m3_day >= 1 ? num(s.m3_day) : 'under 1'} m³ of water a day` : ''} (operator’s figures in the register){/if}
</p>
{#if s.areas?.length}
	<p class="serves">
		Area served <span class="meta">(<span lang="et">piirkonnad</span>)</span>: {s.areas.slice(0, 10).join('; ')}{#if s.areas.length > 10} and {s.areas.length - 10} more{/if}.
		{#if s.loc}<a href="/map#ee">On the map</a>{approx ? ' (approximate position: the centre of a place it serves)' : ''}.{/if}
	</p>
{/if}
{#if !s.in_register}
	<p class="callout">This system is not in the Health Board’s current register of water systems. It may have been closed or merged into another system, so these results may not describe the water supplied today.</p>
{/if}

<StatusBanner verdict={v} />
<p class="note">A test result, not a legal violation. Data through {date(data.ee.data_through)}; {num(s.n_samples ?? 0)} published samplings since {sinceYear}{s.last_sample ? `, the latest on ${date(s.last_sample)}` : ''}.</p>

<h2 id="quality">What’s in the water</h2>
<p class="note">Each card shows the latest published result for one group of parameters, the legal limit from the drinking-water regulation, and the inspector’s verdict. “Not tested” is not the same as “below the limit”.</p>
<div class="grid">
	{#each groups as g (g)}<EeCard grp={g} card={cards.get(g)} {sinceYear} />{/each}
</div>

<section class="actions">
	<h2 id="actions">What you can do</h2>
	<ul>
		<li><b>Check current advice.</b> When a result fails, the Health Board (<span lang="et">Terviseamet</span>) assesses the risk and decides on restrictions, and the operator must inform consumers. Ask {s.operator ?? 'the operator'} or see the <a href={HEALTH_BOARD_WATER} target="_blank" rel="noopener">Health Board’s drinking-water pages</a>.</li>
		<li><b>Read the official results.</b> The <a href={systemUrl(s.id)} target="_blank" rel="noopener">Health Board’s page for this system</a> lists every published sample with the inspector’s assessment.</li>
		<li><b>Ask the operator.</b> {s.operator ? `${s.operator} runs` : 'The operator runs'} this system and can explain a result and what is being done about it.</li>
		<li><b>Ask about lead in your building.</b> Lead at the tap usually comes from a building’s own pipes, which most of these samples do not describe. Your landlord, building manager or the Health Board can tell you more.</li>
	</ul>
</section>

<h2>More about this system</h2>

{#if s.rating === 'mittevastav' || s.notes}
	<details class="section" open={s.rating === 'mittevastav'}>
		<summary>The Health Board’s rating <small>{s.rating === 'mittevastav' ? 'does not comply' : s.rating === 'vastav' ? 'complies' : 'none'}</small></summary>
		<div class="inner">
			<p>Latest overall rating: <b>{s.rating === 'mittevastav' ? 'does not comply' : s.rating === 'vastav' ? 'complies' : 'not given'}</b>{#if s.rating} (<span lang="et">{s.rating}</span>){/if}{s.rating_date ? `, ${date(s.rating_date)}` : ''}.</p>
			{#if s.notes}
				<p>Inspector’s note, in Estonian, as published:</p>
				<blockquote lang="et">{s.notes}</blockquote>
			{/if}
		</div>
	</details>
{/if}

<details class="section" open={healthFails.length > 0}>
	<summary>Failed health-based results <small>{healthFails.length ? `${healthFails.length} since ${sinceYear}` : `none since ${sinceYear}`}</small></summary>
	<div class="inner">
		{#if healthFails.length}
			<table>
				<thead><tr><th>Date</th><th>Parameter</th><th class="n">Result</th><th>Limit</th><th>Where</th><th></th></tr></thead>
				<tbody>
					{#each healthFails as f, i (i)}
						<tr><td>{date(f.date)}</td><td>{pname(f.name)}</td><td class="n">{result(f.rq, f.unit)}</td><td>{f.lim ?? ''}</td><td>{f.point ?? ''}</td>
							<td>{#if f.open}<b>latest result</b>{/if}</td></tr>
					{/each}
				</tbody>
			</table>
		{:else}
			<p>Every published health-based result since {sinceYear} met the requirements.</p>
		{/if}
		{#if s.n_flag_only}<p class="note">The inspector also marked {s.n_flag_only} lab report(s) as not meeting the requirements without any result in them marked as failing{s.last_flag_only ? ` (latest ${date(s.last_flag_only)})` : ''}.</p>{/if}
	</div>
</details>

<details class="section">
	<summary>Failed indicator and other results <small>{otherFails.length ? `${otherFails.length} shown` : 'none'}</small></summary>
	<div class="inner">
		<p class="note">Indicators (<i lang="et">indikaatorid</i>) are not health limits: they flag water that is unpleasant, or a plant or network that is not working as it should. Iron and manganese come from Estonian groundwater itself. Only indicator bacteria in the last 12 months, and radiological screening values, affect the bottom line.</p>
		{#if otherFails.length}
			<table>
				<thead><tr><th>Date</th><th>Parameter</th><th class="n">Result</th><th>Requirement</th><th>Where</th></tr></thead>
				<tbody>
					{#each otherFails as f, i (i)}
						<tr><td>{date(f.date)}</td><td>{pname(f.name)}</td><td class="n">{result(f.rq, f.unit)}</td><td>{f.lim ?? ''}</td><td>{f.point ?? ''}</td></tr>
					{/each}
				</tbody>
			</table>
			{#if failed.length >= 60}<p class="note">Only the 60 most recent failed results are listed; the rest are on the Health Board’s page.</p>{/if}
		{/if}
	</div>
</details>

<details class="section">
	<summary>About this record</summary>
	<div class="inner">
		<dl class="facts">
			<dt>System ID</dt><dd>{s.id}</dd>
			{#if s.operator}<dt>Operator</dt><dd>{s.operator} <span class="meta">(<span lang="et">veekäitleja</span>)</span></dd>{/if}
			{#if s.types}<dt>Sector</dt><dd lang="et">{s.types}</dd>{/if}
			<dt>Samplings</dt><dd>{num(s.n_samples ?? 0)}{s.first_sample ? ` from ${date(s.first_sample)} to ${date(s.last_sample)}` : ''}{s.n_points_sampled ? ` at ${num(s.n_points_sampled)} sampling points` : ''}</dd>
			{#if s.purposes?.length}<dt>Why sampled</dt><dd>{#each s.purposes as p, i (p.purpose)}{i ? '; ' : ''}{purpose(p.purpose)} {num(p.n)}{/each}</dd>{/if}
			{#if s.last_inspection}<dt>Last inspection</dt><dd>{date(s.last_inspection)}</dd>{/if}
			{#if s.control_plan_until}<dt>Monitoring plan</dt><dd>valid until {date(s.control_plan_until)}</dd>{/if}
		</dl>
		<p class="note">Most samplings are the operator’s own compulsory monitoring (<span lang="et">enesekontroll</span>), checked by the Health Board. A result failing at one sampling point counts as resolved once a later sample of the same parameter anywhere in the system passes.</p>
	</div>
</details>

<p class="note" style="margin-top:22px">
	Source: Terviseamet – vee terviseohutuse infosüsteem (CC BY-SA 3.0); this page and its data are adapted by Water Atlas and shared under <a href="https://creativecommons.org/licenses/by-sa/3.0/" target="_blank" rel="noopener">CC BY-SA 3.0</a>.
	<a href={dataUrl(`intl/ee/system/${s.id}.json`)}>This record as JSON</a> ·
	<a href="/ee">How the bottom line is decided</a> ·
	<a href="/corrections">Report an error</a>
</p>

<style>
	.grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(215px, 1fr)); gap: 10px; margin: 10px 0 4px; }
	.serves { font-size: 14px; }
	.actions ul { list-style: none; padding: 0; margin: 0; display: grid; gap: 8px; }
	.actions li { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); padding: 12px 14px; font-size: 14.5px; }
	blockquote { margin: 6px 0; padding: 8px 12px; border-left: 3px solid var(--line); background: var(--surface); font-size: 14px; white-space: pre-line; }
	table { font-size: 13.5px; }
</style>
