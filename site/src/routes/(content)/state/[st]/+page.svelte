<script lang="ts">
	import { num, pct } from '$lib/format';
	import type { County } from '$lib/types';
	let { data } = $props();
	const since = $derived(data.meta.recent_since.slice(0, 4));

	type Key = 'name' | 'population' | 'n_cws' | 'mcl5_pop_pct' | 'hb5_pop_pct' | 'lead_over_systems' | 'pfas_over_systems' | 'surface_pct' | 'private_well_pct';
	let key = $state<Key>('name');
	let dir = $state(1);
	const rows = $derived(
		[...data.counties].sort((a: County, b: County) => {
			const x = a[key], y = b[key];
			if (typeof x === 'string' || typeof y === 'string') return dir * String(x ?? '').localeCompare(String(y ?? ''));
			return dir * ((x ?? -1) - (y ?? -1));
		})
	);
	function sort(k: Key) {
		if (key === k) dir = -dir;
		else { key = k; dir = k === 'name' ? 1 : -1; }
	}
	const cols: [Key, string][] = [
		['population', 'Residents'], ['n_cws', 'Systems'], ['mcl5_pop_pct', 'Over a limit'],
		['hb5_pop_pct', 'Any health-based'], ['lead_over_systems', 'Lead over'], ['pfas_over_systems', 'PFAS over'],
		['surface_pct', 'Surface water'], ['private_well_pct', 'Private wells']
	];
	const total = $derived(data.counties.reduce((n, c) => n + c.n_cws, 0));
</script>

<svelte:head>
	<title>{data.name} drinking water by county · Water Atlas</title>
	<meta name="description" content="Drinking water systems, violations, lead and PFAS findings for each of the {data.counties.length} counties in {data.name}." />
</svelte:head>

<p class="crumbs"><a href="/states">States</a></p>
<h1>{data.name}</h1>
<p>{num(data.counties.length)} counties, {num(total)} community water system listings. Select a column heading to sort.</p>

<div class="scroll">
	<table>
		<thead>
			<tr>
				<th aria-sort={key === 'name' ? (dir > 0 ? 'ascending' : 'descending') : undefined}><button class="linkish" onclick={() => sort('name')}>County</button></th>
				{#each cols as [k, label] (k)}
					<th class="n" aria-sort={key === k ? (dir > 0 ? 'ascending' : 'descending') : undefined}><button class="linkish" onclick={() => sort(k)}>{label}</button></th>
				{/each}
			</tr>
		</thead>
		<tbody>
			{#each rows as c (c.fips)}
				<tr>
					<td><a href="/county/{c.fips}">{c.full_name}</a></td>
					<td class="n">{num(c.population)}</td>
					<td class="n">{num(c.n_cws)}</td>
					<td class="n">{pct(c.mcl5_pop_pct)}</td>
					<td class="n">{pct(c.hb5_pop_pct)}</td>
					<td class="n">{c.lead_tested_systems ? `${c.lead_over_systems} of ${c.lead_tested_systems}` : '–'}</td>
					<td class="n">{c.pfas_tested_systems ? `${c.pfas_over_systems} of ${c.pfas_tested_systems}` : 'not tested'}</td>
					<td class="n">{pct(c.surface_pct)}</td>
					<td class="n">{pct(c.private_well_pct)}</td>
				</tr>
			{/each}
		</tbody>
	</table>
</div>
<p class="note">
	“Over a limit” and “Any health-based” are the estimated share of people on community water whose utility had such a
	violation since {since}. “Lead over” and “PFAS over” count tested systems. “Private wells” is a 2015 estimate.
	<a href="/about">Definitions</a>.
</p>

<style>
	.scroll { overflow-x: auto; }
	table { min-width: 720px; font-size: 14px; }
	th button { font-size: 12.5px; font-weight: 600; color: var(--muted); text-decoration: none; }
	th[aria-sort] button { color: var(--ink); text-decoration: underline; }
</style>
