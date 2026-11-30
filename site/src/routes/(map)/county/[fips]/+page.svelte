<script lang="ts">
	import { untrack } from 'svelte';
	import SystemCard from '$lib/components/SystemCard.svelte';
	import { dataUrl } from '$lib/data';
	import { num, pct, plural, title } from '$lib/format';
	import { STATE_NAMES } from '$lib/labels';
	import type { CountySystem } from '$lib/types';
	import { ui } from '$lib/ui.svelte';

	let { data } = $props();
	const c = $derived(data.county);
	const cws = $derived(data.systems);
	const since = $derived(data.meta.recent_since.slice(0, 4));

	$effect(() => { const fips = c.fips; untrack(() => ui.showCounty(fips)); });

	// Utilities whose mapped area covers the chosen spot go first.
	const here = $derived(new Set(ui.spot?.fips === c.fips ? ui.spot.systems : []));
	const ordered = $derived([...cws.filter((s) => here.has(s.pwsid)), ...cws.filter((s) => !here.has(s.pwsid))]);

	const SHOW = 25;
	let filter = $state('');
	let all = $state(false);
	let others = $state<CountySystem[] | null>(null);
	$effect(() => { c.fips; filter = ''; all = false; others = null; });

	const shown = $derived.by(() => {
		const q = filter.trim().toLowerCase();
		if (q) return ordered.filter((s) => s.name.toLowerCase().includes(q));
		return all ? ordered : ordered.slice(0, SHOW);
	});

	async function loadOthers() {
		others = await fetch(dataUrl(`county/${c.fips}.other.json`)).then((r) => r.json());
	}

	const description = $derived(
		`${c.full_name}, ${c.state}: ${num(c.n_cws)} community water ${plural(c.n_cws, 'system')}. ` +
		`${num(c.mcl5_systems)} exceeded a contaminant limit since ${since}. Sources, violations, lead and PFAS results for each utility.`
	);
</script>

<svelte:head>
	<title>{c.full_name}, {c.state} drinking water · Water Atlas</title>
	<meta name="description" content={description} />
</svelte:head>

<p class="crumbs"><a href="/map">Map</a> › <a href="/state/{c.state}">{STATE_NAMES[c.state] ?? c.state}</a></p>
<h1>{c.full_name}, {c.state}</h1>
<p class="sub">{#if c.population}{num(c.population)} residents{/if}</p>

{#if ui.spot?.fips === c.fips}
	<div class="spot" role="status">
		<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path fill="#c0321f" d="M12 2a7 7 0 0 0-7 7c0 5 7 13 7 13s7-8 7-13a7 7 0 0 0-7-7zm0 9.5A2.5 2.5 0 1 1 12 6.5a2.5 2.5 0 0 1 0 5z" /></svg>
		<span>
			{#if ui.spot.zip && here.size}
				{@const names = cws.filter((x) => here.has(x.pwsid))}
				{names.length} {plural(names.length, 'utility serves', 'utilities serve')} ZIP <b>{ui.spot.zip}</b> here, by their own
				records or because their mapped area covers the ZIP’s centre:
				{#each names as x, i (x.pwsid)}{i ? ', ' : ''}<a href="/utility/{x.pwsid}"><b>{title(x.name).replace(/\.$/, '')}</b></a>{/each}.
				A ZIP covers many streets; enter your street address for an exact match, or check your water bill.
			{:else if here.size}
				{@const names = cws.filter((x) => here.has(x.pwsid))}
				<b>{ui.spot.label}</b> falls inside {names.length} mapped service {plural(names.length, 'area')}:
				{#each names as x, i (x.pwsid)}{i ? ' and ' : ''}<a href="/utility/{x.pwsid}"><b>{title(x.name)}</b></a>{/each}.
				Your water bill will say which one is yours.
			{:else}
				No mapped service area covers <b>{ui.spot.label}</b>. You may be on a <a href="/wells">private well</a>, or on a
				utility whose area has not been mapped — check the list below for a name you recognise.
			{/if}
		</span>
	</div>
{:else if cws.some((x) => x.mapped)}
	<div class="spot"><span>Shaded shapes on the map are utility service areas. Click where you live to see which one covers you.</span></div>
{/if}

<div class="box">
	{#if !cws.length}
		<p>No community water system is listed for this county. Residents most likely rely on
			<a href="/wells">private wells</a> or a system based in a neighbouring county.</p>
	{:else}
		<p><b>{num(c.n_cws)}</b> community water {plural(c.n_cws, 'system serves', 'systems serve')} this county{#if cws.length > 1}; the largest is
			<a href="/utility/{cws[0].pwsid}"><b>{title(cws[0].name)}</b></a>{/if}.</p>
		{#if c.surface_pct != null}
			<p>About <b>{pct(c.surface_pct)}</b> of people on public water get it mainly from rivers, lakes or reservoirs; the rest from wells.</p>
		{/if}
	{/if}
	{#if (c.private_well_pct ?? 0) >= 3}
		<p>Roughly <b>{pct(c.private_well_pct)}</b> of residents use <a href="/wells">private wells</a> (2015 estimate). Nobody tests those but the owner.</p>
	{/if}
</div>

{#if cws.length}
	<div class="tiles three">
		<div class="tile act"><b>{num(c.act_systems)}</b><span>need attention now</span></div>
		<div class="tile watch"><b>{num(c.watch_systems)}</b><span>worth knowing: a finding in five years</span></div>
		<div class="tile ok"><b>{num(c.n_cws - c.act_systems - c.watch_systems)}</b><span>no concerns on record</span></div>
	</div>
	<p class="note">
		{num(c.mcl5_systems)} went over a contaminant limit since {since} ·
		{num(c.lead_over_systems)} of {num(c.lead_tested_systems)} tested are above the lead action level ·
		{#if c.pfas_tested_systems}{num(c.pfas_over_systems)} of {num(c.pfas_tested_systems)} tested had PFOA/PFOS above 4 ppt{:else}none were in the PFAS testing round{/if}
	</p>

	<h2>Community water systems</h2>
	<p class="note">Most serious first within your location; open one for details, or go to its full water report.</p>
	{#if cws.length > 8}
		<input class="filter" type="search" placeholder="Filter by utility name" aria-label="Filter utilities by name" bind:value={filter} />
	{/if}
	{#each shown as s (s.pwsid)}
		<SystemCard system={s} {since} here={here.has(s.pwsid)} />
	{:else}
		<p class="note">No match.</p>
	{/each}
	{#if !filter && !all && ordered.length > SHOW}
		<button class="more" onclick={() => (all = true)}>Show all {ordered.length}</button>
	{/if}
{/if}

{#if c.n_noncommunity}
	<h2>Other public systems</h2>
	<p class="note">{num(c.n_noncommunity)} schools, workplaces, campgrounds and similar places with their own water supply.</p>
	{#if others}
		{#each others as s (s.pwsid)}<SystemCard system={s} {since} />{/each}
	{:else}
		<button class="more" onclick={loadOthers}>Show them</button>
	{/if}
{/if}

<p class="note" style="margin-top:22px">
	Data through {data.meta.sdwis_asof}. <a href="/about">Sources and method</a> · <a href="/corrections">Report an error</a>
</p>

<style>
	.tiles.three { grid-template-columns: repeat(3, 1fr); }
</style>
