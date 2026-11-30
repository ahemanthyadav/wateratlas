<script lang="ts">
	import StatusBanner from '$lib/components/StatusBanner.svelte';
	import { dataUrl } from '$lib/data';
	import { num } from '$lib/format';
	import {
		arsUrl, date, frVerdict, GROUP_ORDER, limit, ministryUrl, MINISTRY_WATER, pname, result, zoneName
	} from '$lib/intl/fr';
	import FrCard from '$lib/intl/fr/FrCard.svelte';

	let { data } = $props();
	const z = $derived(data.zone);
	const sinceYear = $derived(data.fr.window_start.slice(0, 4));
	const name = $derived(zoneName(z.name));
	const v = $derived(frVerdict(z, sinceYear));
	const main = $derived(z.communes?.[0]);
	const cards = $derived(new Map((z.cards ?? []).map((c) => [c.grp, c])));
	// Most serious first, untested last; within a level keep the fixed group order.
	const RANK = { act: 0, watch: 1, ok: 2, unknown: 3 } as const;
	const groups = $derived(
		[...GROUP_ORDER].sort((a, b) => RANK[cards.get(a)?.state ?? 'unknown'] - RANK[cards.get(b)?.state ?? 'unknown'])
	);
	const failed = $derived(z.failed ?? []);
	const limitFails = $derived(failed.filter((f) => f.kind === 'limit'));
	const refFails = $derived(failed.filter((f) => f.kind === 'reference'));
	const where = $derived(main ? `${main.name}${z.dept_name && z.dept_name !== main.name ? `, ${z.dept_name}` : ''}` : (z.dept_name ?? ''));
	const latestYear = $derived(+data.fr.data_through.slice(0, 4));
</script>

<svelte:head>
	<title>{name}{main ? ` (${main.name})` : ''} tap water · France · Water Atlas</title>
	<meta name="description" content="{name} supply zone{where ? ` in ${where}` : ''}: {v.title.toLowerCase()}. Official tap-water results for lead, PFAS, nitrate, arsenic, pesticides and bacteria." />
</svelte:head>

<p class="crumbs">
	<a href="/fr">France</a>
	{#if z.region_name}{' › '}{z.region_name}{/if}
	{#if main}{' › '}<a href="/fr/commune/{main.code}">{main.name}</a>{/if}
</p>

<p class="eyebrow">Supply zone report</p>
<h1>{name}</h1>
<p class="sub">
	Supply zone (<span lang="fr">unité de distribution</span>) {z.id}{where ? ` · ${where}` : ''}
	{#if z.operator}<br />Operated by {z.operator}{#if z.owner && z.owner !== z.operator} for {z.owner}{/if}{/if}
</p>
{#if z.communes?.length}
	<p class="serves">
		Serves {#each z.communes.slice(0, 12) as c, i (c.code)}{i ? ', ' : ''}<a href="/fr/commune/{c.code}">{c.name}</a>{#if c.quartiers} <span class="meta">({c.quartiers})</span>{/if}{/each}{#if z.communes.length > 12} and {z.communes.length - 12} more communes{/if}.
	</p>
{/if}
{#if !z.current}
	<p class="callout">This zone is not in the {latestYear - 1} or {latestYear} commune lists{z.links_year ? ` (last listed in ${z.links_year})` : ''}. It may have been merged into another zone or closed, so these results may not describe the water supplied today. Check the commune’s page for its current zones.</p>
{/if}

<StatusBanner verdict={v} />
<p class="note">A test result, not a legal violation. Data through {date(data.fr.data_through)}; {num(z.n_samples ?? 0)} samples since {sinceYear}{z.last_sample ? `, the latest on ${date(z.last_sample)}` : ''}.</p>

<h2 id="quality">What’s in the water</h2>
<p class="note">Each card shows the latest official result for one group of parameters and the legal limit it is compared with, as written in the ministry’s files. “Not tested” is not the same as “below the limit”.</p>
<div class="grid">
	{#each groups as g (g)}<FrCard grp={g} card={cards.get(g)} {sinceYear} />{/each}
</div>

<section class="actions">
	<h2 id="actions">What you can do</h2>
	<ul>
		<li><b>Check current advice.</b> If a limit is exceeded, the regional health agency decides whether the water can still be drunk, and the operator and town hall must inform residents. Ask your town hall (<i lang="fr">mairie</i>) or see your <a href={arsUrl(z.region)} target="_blank" rel="noopener">regional health agency (ARS{z.region_name ? ` ${z.region_name}` : ''})</a>.</li>
		<li><b>Read the official results.</b> The <a href={ministryUrl(z.region)} target="_blank" rel="noopener">health ministry’s results site</a> shows every sample bulletin with the agency’s conclusion; choose the département and commune{main ? ` (${main.name})` : ''}. Your water bill also includes a yearly summary from the ARS.</li>
		<li><b>Ask the operator.</b> {z.operator ? `${z.operator} runs` : 'The operator runs'} this network and can explain a result and what is being done about it.</li>
		<li><b>Ask about lead in your building.</b> Lead at the tap usually comes from a building’s own pipes, which these samples do not describe. Your landlord, building manager or ARS can tell you more; general information is on the <a href={MINISTRY_WATER} target="_blank" rel="noopener">health ministry’s tap-water pages</a>.</li>
	</ul>
</section>

<h2>More about this zone</h2>

<details class="section" open={limitFails.length > 0}>
	<summary>Results over a health-based limit <small>{limitFails.length ? `${limitFails.length} since ${sinceYear}` : `none since ${sinceYear}`}</small></summary>
	<div class="inner">
		{#if limitFails.length}
			<table>
				<thead><tr><th>Date</th><th>Parameter</th><th class="n">Result</th><th>Limit</th><th></th></tr></thead>
				<tbody>
					{#each limitFails as f, i (i)}
						<tr><td>{date(f.date)}</td><td>{pname(f.name)}</td><td class="n">{result(f.rq, f.unit)}</td><td>{limit(f.lim)}</td>
							<td>{#if f.open}<b>latest result</b>{:else if f.derog}under exemption{/if}</td></tr>
					{/each}
				</tbody>
			</table>
		{:else}
			<p>Every health-based result since {sinceYear} met its limit.</p>
		{/if}
		{#if z.n_flag_only}<p class="note">The agency also marked {z.n_flag_only} sample(s) as not meeting the limits without the failing result being in the published file{z.last_flag_only ? ` (latest ${date(z.last_flag_only)})` : ''}.</p>{/if}
	</div>
</details>

<details class="section">
	<summary>Results outside an indicator reference <small>{z.n_ref ? `${z.n_ref} since ${sinceYear}` : 'none'}</small></summary>
	<div class="inner">
		<p class="note">Indicator references (<i lang="fr">références de qualité</i>) are not health limits: they flag water that is unpleasant or a plant or network that is not working as it should. Only bacterial indicators in the last 12 months affect the bottom line.</p>
		{#if refFails.length}
			<table>
				<thead><tr><th>Date</th><th>Parameter</th><th class="n">Result</th><th>Reference</th></tr></thead>
				<tbody>
					{#each refFails as f, i (i)}
						<tr><td>{date(f.date)}</td><td>{pname(f.name)}</td><td class="n">{result(f.rq, f.unit)}</td><td>{limit(f.ref)}</td></tr>
					{/each}
				</tbody>
			</table>
			{#if (z.n_ref ?? 0) > refFails.length}<p class="note">Showing the most recent {refFails.length} of {num(z.n_ref ?? 0)}; the rest are in the ministry’s files.</p>{/if}
		{/if}
	</div>
</details>

<details class="section">
	<summary>About this record</summary>
	<div class="inner">
		<dl class="facts">
			<dt>Zone code</dt><dd>{z.id}</dd>
			{#if z.operator}<dt>Operator</dt><dd>{z.operator}</dd>{/if}
			{#if z.owner}<dt>Owner</dt><dd>{z.owner} <span class="meta">(<span lang="fr">maître d’ouvrage</span>)</span></dd>{/if}
			{#if z.uge}<dt>Management unit</dt><dd>{z.uge}</dd>{/if}
			<dt>Samples</dt><dd>{num(z.n_samples ?? 0)} from {date(z.first_sample)} to {date(z.last_sample)}</dd>
			{#if z.dept_name}<dt>Département</dt><dd>{z.dept_name} ({z.dept})</dd>{/if}
		</dl>
		<p class="note">Some samples are taken at the treatment plant or a main that feeds several zones; the health agency reports them against each zone it feeds, and so do we.</p>
	</div>
</details>

<p class="note" style="margin-top:22px">
	Source: Ministère chargé de la santé, contrôle sanitaire de l’eau distribuée (Licence Ouverte 2.0).
	<a href={dataUrl(`intl/fr/zone/${z.id}.json`)}>This record as JSON</a> ·
	<a href="/fr">How the bottom line is decided</a> ·
	<a href="/corrections">Report an error</a>
</p>

<style>
	.grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(215px, 1fr)); gap: 10px; margin: 10px 0 4px; }
	.serves { font-size: 14px; }
	.actions ul { list-style: none; padding: 0; margin: 0; display: grid; gap: 8px; }
	.actions li { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); padding: 12px 14px; font-size: 14.5px; }
	table { font-size: 13.5px; }
</style>
