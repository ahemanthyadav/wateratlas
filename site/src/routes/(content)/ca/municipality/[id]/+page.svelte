<script lang="ts">
	import StatusChip from '$lib/components/StatusChip.svelte';
	import { num } from '$lib/format';
	import { CATEGORY_HELP, date, LINKS, tidy } from '$lib/intl/ca';

	let { data } = $props();
	const c = $derived(data.muni);
	const m = $derived(data.ca);
	const since = $derived(m.fiscal_years[0]);
	const latest = $derived(m.fiscal_years[m.fiscal_years.length - 1]);
	const RANK = { act: 0, watch: 1, ok: 2, unknown: 3 } as const;
	const sorted = $derived([...(c.systems ?? [])].sort((a, b) =>
		Number(!!b.residential) - Number(!!a.residential) || RANK[a.status] - RANK[b.status] || a.name.localeCompare(b.name)));
	const homes = $derived(sorted.filter((s) => s.current && s.residential));
	const others = $derived(sorted.filter((s) => s.current && !s.residential));
	const older = $derived(sorted.filter((s) => !s.current));
	const ls = $derived(c.lead_strategy);
</script>

<svelte:head>
	<title>{c.name} drinking water{c.upper_tier ? ` · ${c.upper_tier}` : ''} · Ontario · Water Atlas</title>
	<meta name="description" content="Drinking-water systems in {c.name}, Ontario, and the provincial records on each: test results, adverse incidents, orders and inspections." />
</svelte:head>

<p class="crumbs"><a href="/international">Countries</a> › <a href="/ca">Canada (Ontario)</a>{#if c.upper_tier}{' › '}{c.upper_tier}{/if}</p>

<p class="eyebrow">Municipality</p>
<h1>{c.name}</h1>
<p class="sub">{c.official ?? c.name}{c.upper_tier ? ` · part of ${c.upper_tier}` : ' · single-tier municipality'}</p>

<h2>Drinking-water systems here</h2>
{#if !c.systems?.length}
	<p>
		No regulated drinking-water system in the ministry’s files is placed in {c.name}. Homes here may be on private
		wells, or on a system located in a neighbouring municipality; some systems could not be placed at all, because
		the ministry’s test results name no place. Your municipality can tell you where your water comes from.
	</p>
{:else if !c.n_systems}
	<p>No system placed in {c.name} has a test result in {latest}; the systems with older results are listed below.</p>
{:else}
	<p>
		{`${num(c.n_systems)} ${c.n_systems === 1 ? 'system has' : 'systems have'} test results in ${latest} and ${c.n_systems === 1 ? 'is' : 'are'} placed in ${c.name} by the ministry’s files${c.n_municipal ? `, ${num(c.n_municipal)} of them municipal residential systems` : ''}.`}
		The water differs from system to system,
		so each has its own report. A system is listed where it is located; it may also supply neighbouring places, and a
		system located elsewhere may supply part of {c.name}.
	</p>
{/if}

{#if homes.length}
	<h3>Systems that supply homes</h3>
	<ul class="systems">
		{#each homes as s (s.id)}
			<li>
				<a href="/ca/system/{s.id}"><b>{s.name}</b></a>
				<StatusChip status={s.status} />
				<span class="meta">{CATEGORY_HELP[s.category] ?? s.category}{#if s.owner} · {tidy(s.owner)}{/if}{#if s.last} · latest test {date(s.last)}{/if}{#if s.how === 'owner'} · owned by the municipality, located elsewhere{/if}</span>
			</li>
		{/each}
	</ul>
{/if}
{#if others.length}
	<h3>Other systems</h3>
	<p class="note">Camps, care homes, businesses, churches and other facilities with their own supply. They do not colour the map.</p>
	<ul class="systems">
		{#each others as s (s.id)}
			<li>
				<a href="/ca/system/{s.id}"><b>{s.name}</b></a>
				<StatusChip status={s.status} />
				<span class="meta">{s.category}{#if s.owner} · {tidy(s.owner)}{/if}{#if s.last} · latest test {date(s.last)}{/if}</span>
			</li>
		{/each}
	</ul>
{/if}
{#if older.length}
	<details class="section">
		<summary>Systems with no test in {latest} <small>{older.length}</small></summary>
		<div class="inner">
			<p class="note">These systems have results only in earlier years. They may have closed or merged; their records may not describe today’s water.</p>
			<ul class="systems">
				{#each older as s (s.id)}<li><a href="/ca/system/{s.id}"><b>{s.name}</b></a> <StatusChip status={s.status} /></li>{/each}
			</ul>
		</div>
	</details>
{/if}
{#if c.systems?.length}
	<p class="note">Each status is about one system and rests on the ministry’s records since {since}: test results, orders and convictions, not a legal finding about today’s water. <a href="/ca#bottom-line">How it is decided</a>.</p>
{/if}

{#if ls}
	<h2>Lead control</h2>
	<p>
		The ministry lists {c.name} among the municipalities with a lead control strategy{ls.identified ? `, identified on ${date(ls.identified)}` : ''}:
		<b>{ls.strategy}</b>.
		{#if ls.cc_status && ls.cc_status !== 'Not applicable'} Corrosion control: {ls.cc_status.toLowerCase()}.{/if}
		{#if ls.lsl_status && ls.lsl_status !== 'Not applicable'} Lead service line replacement: {ls.lsl_status.toLowerCase()}.{/if}
	</p>
{/if}

<h2>Official sources</h2>
<ul>
	<li>Your <a href={LINKS.phu} target="_blank" rel="noopener">local public health unit</a> issues drinking-water advisories, such as boil-water advisories.</li>
	<li>The owner of each system (for municipal systems, {c.name} or {c.upper_tier ?? 'the municipality'}) must prepare an annual report on it.</li>
	<li>The province’s <a href={LINKS.drinkingWater} target="_blank" rel="noopener">drinking water pages</a> explain the rules, and <a href={LINKS.lead} target="_blank" rel="noopener">flushing and sampling for lead</a> covers lead at home.</li>
</ul>

<style>
	.systems { list-style: none; padding: 0; margin: 10px 0; display: grid; gap: 8px; }
	.systems li { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); padding: 10px 14px; display: flex; flex-wrap: wrap; gap: 6px 10px; align-items: center; }
	.systems .meta { flex-basis: 100%; }
</style>
