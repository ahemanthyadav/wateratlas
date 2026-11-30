<script lang="ts">
	import { dataUrl } from '$lib/data';
	import { num, pct } from '$lib/format';
	import { GROUPS, STATUS_LABEL, type IeStatus } from '$lib/intl/ie';
	import StatusPill from '$lib/intl/ie/StatusPill.svelte';

	let { data } = $props();
	const la = $derived(data.la);
	const m = $derived(data.ie);
	const LEVELS: IeStatus[] = ['act', 'watch', 'ok', 'unknown'];
	const total = $derived(la.zones.length);
</script>

<svelte:head>
	<title>{la.name}: public water supplies · Ireland · Water Atlas</title>
	<meta name="description" content="The {total} public water supply zones in {la.name}, Ireland, serving {num(la.pop)} people, with the EPA’s Remedial Action List and test-result findings for each." />
</svelte:head>

<p class="crumbs"><a href="/ie">Ireland</a> › {la.name}</p>
<p class="eyebrow">Local authority area</p>
<h1>{la.name}</h1>
<p class="sub">{total} public supply {total === 1 ? 'zone' : 'zones'} · {num(la.pop)} people{la.county !== la.name ? ` · County ${la.county}` : ''}</p>

{#if !m.results_loaded}
	<div class="callout">The EPA’s test results are not in this build yet; only the Remedial Action List has been checked. “No recent tests” here means “not checked yet”, not “no concerns”.</div>
{/if}

<table class="levels">
	<thead><tr><th>Bottom line</th><th class="n">Zones</th><th class="n">People</th><th class="n">Share of people</th></tr></thead>
	<tbody>
		{#each LEVELS as l (l)}
			<tr>
				<td><StatusPill status={l} /></td>
				<td class="n">{la.n[l] ? num(la.n[l]) : '–'}</td>
				<td class="n">{la.people[l] ? num(la.people[l]) : '–'}</td>
				<td class="n">{la.people[l] ? pct((100 * (la.people[l] ?? 0)) / la.pop) : '–'}</td>
			</tr>
		{/each}
	</tbody>
</table>
<p class="note">Counts, not a ranking. Group water schemes and private supplies are not included.</p>

<h2>Supply zones</h2>
<table>
	<thead><tr><th>Zone</th><th class="n">People</th><th>Bottom line</th><th>Why</th></tr></thead>
	<tbody>
		{#each la.zones as z (z.code)}
			<tr>
				<td><a href="/ie/zone/{z.code}">{z.name}</a></td>
				<td class="n">{num(z.pop)}</td>
				<td><StatusPill status={z.status} /></td>
				<td class="meta">
					{[z.ral ? 'Remedial Action List' : '', ...(z.act_groups ?? []).map((g) => GROUPS[g].label)].filter(Boolean).join(', ')}
				</td>
			</tr>
		{/each}
	</tbody>
</table>
<p class="note">
	Largest zones first. {STATUS_LABEL.act}: on the EPA’s Remedial Action List or a recent unresolved failure of a health
	limit. <a href="/ie#bottom-line">How the bottom line is decided</a> ·
	<a href={dataUrl(`intl/ie/county/${la.slug}.json`)}>This list as JSON</a>
</p>

<style>
	table { width: 100%; border-collapse: collapse; font-size: 14px; margin: 8px 0 12px; }
	th, td { text-align: left; vertical-align: top; padding: 6px 8px; border-bottom: 1px solid var(--line); }
	th { color: var(--muted); font-weight: 600; font-size: 13px; }
	.n { text-align: right; white-space: nowrap; }
</style>
