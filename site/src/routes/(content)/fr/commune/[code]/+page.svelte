<script lang="ts">
	import { num } from '$lib/format';
	import { arsUrl, date, ministryUrl, zoneName } from '$lib/intl/fr';
	import FrChip from '$lib/intl/fr/FrChip.svelte';

	let { data } = $props();
	const c = $derived(data.commune);
	const sinceYear = $derived(data.fr.window_start.slice(0, 4));
	const RANK = { act: 0, watch: 1, ok: 2, unknown: 3 } as const;
	const all = $derived([...(c.zones ?? [])].sort((a, b) => RANK[a.status] - RANK[b.status] || a.name.localeCompare(b.name)));
	const zones = $derived(all.filter((z) => z.current));
	const older = $derived(all.filter((z) => !z.current));
	const one = $derived(zones.length === 1 ? zones[0] : null);
</script>

<svelte:head>
	<title>{c.name} tap water{c.dept_name ? ` · ${c.dept_name}` : ''} · France · Water Atlas</title>
	<meta name="description" content="Tap water in {c.name}: the {c.n_zones === 1 ? 'supply zone' : `${c.n_zones} supply zones`} serving the commune and their official test results for lead, PFAS, nitrate, pesticides and bacteria." />
</svelte:head>

<p class="crumbs"><a href="/fr">France</a>{#if c.region_name}{' › '}{c.region_name}{/if}{#if c.dept_name}{' › '}{c.dept_name}{/if}</p>

<p class="eyebrow">Commune</p>
<h1>{c.name}</h1>
<p class="sub">
	INSEE code {c.code}{#if c.dept_name} · {c.dept_name}{/if}{#if c.pop} · {num(c.pop)} residents{/if}
	{#if c.merged}<br />This former commune has merged into another; it is still listed separately in the water data.{/if}
</p>

<h2>Who supplies the water</h2>
{#if !zones.length}
	<p>The latest lists name no supply zone for {c.name}.</p>
{:else if one}
	<p>One supply zone serves {c.name}. Its report has the bottom line and every result.</p>
{:else}
	<p>{num(c.n_zones)} supply zones serve parts of {c.name}. The water differs from zone to zone, so each has its own report; the quarter names come from the health agency’s list. Your water bill or town hall can tell you which zone is yours.</p>
{/if}

<ul class="zones">
	{#each zones as z (z.id)}
		<li>
			<a href="/fr/zone/{z.id}"><b>{zoneName(z.name)}</b></a>
			<FrChip status={z.status} />
			<span class="meta">{#if z.quartiers}{z.quartiers} · {/if}{#if z.operator}{z.operator} · {/if}{#if z.last}latest sample {date(z.last)}{/if}</span>
		</li>
	{/each}
</ul>
{#if older.length}
	<details class="section">
		<summary>Zones in older lists only <small>{older.length}</small></summary>
		<div class="inner">
			<p class="note">These zones served {c.name} in an earlier year’s list but not in the latest two. They may have been merged or closed; their results may not describe today’s water.</p>
			<ul class="zones">
				{#each older as z (z.id)}
					<li><a href="/fr/zone/{z.id}"><b>{zoneName(z.name)}</b></a> <FrChip status={z.status} /> <span class="meta">{#if z.quartiers}{z.quartiers} · {/if}{#if z.last}latest sample {date(z.last)}{/if}</span></li>
				{/each}
			</ul>
		</div>
	</details>
{/if}
<p class="note">Each status is about one supply zone and rests on official test results since {sinceYear}: a test result, not a legal violation. <a href="/fr">How it is decided</a>.</p>

<h2>Official sources</h2>
<ul>
	<li>The <a href={ministryUrl(c.region)} target="_blank" rel="noopener">health ministry’s results site</a> has every sample bulletin for {c.name}: choose the département{c.dept ? ` (${c.dept})` : ''} and then the commune.</li>
	<li>Your <a href={arsUrl(c.region)} target="_blank" rel="noopener">regional health agency (ARS{c.region_name ? ` ${c.region_name}` : ''})</a> publishes notices when the water should not be drunk.</li>
	<li>The town hall (<i lang="fr">mairie</i>) must display the latest results.</li>
</ul>

<style>
	.zones { list-style: none; padding: 0; margin: 10px 0; display: grid; gap: 8px; }
	.zones li { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); padding: 10px 14px; display: flex; flex-wrap: wrap; gap: 6px 10px; align-items: center; }
	.zones .meta { flex-basis: 100%; }
</style>
