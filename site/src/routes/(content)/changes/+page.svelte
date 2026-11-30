<script lang="ts">
	import { longDate, num, title } from '$lib/format';
	let { data } = $props();
	const c = $derived(data.changes);
</script>

<svelte:head>
	<title>What’s new · Water Atlas</title>
	<meta name="description" content="Health-based drinking water violations newly reported to EPA in the latest quarterly update." />
</svelte:head>

<h1>What’s new</h1>
<p>
	Health-based violations at community water systems that were first reported to EPA between {longDate(c.since)} and
	{longDate(c.through)}: <b>{num(data.meta.national.new_hb_violations)}</b> in total across all public systems.
	The {num(c.items.length)} at the largest utilities are listed here.
</p>
<p class="note">A newly reported violation may describe something that happened months earlier, and may already be fixed. Open the utility for dates and status.</p>

<table>
	<thead><tr><th>Utility</th><th>Where</th><th class="n">People</th><th>What</th><th>Reported</th></tr></thead>
	<tbody>
		{#each c.items as it, i (i)}
			<tr>
				<td><a href="/utility/{it.pwsid}">{title(it.name)}</a></td>
				<td>{#if it.fips}<a href="/county/{it.fips}">{it.county}</a>, {/if}{it.state}</td>
				<td class="n">{num(it.pop)}</td>
				<td>{title(it.what ?? '')}{#if it.detail && it.detail !== it.what}<br /><span class="meta">{it.detail}</span>{/if}</td>
				<td>{it.date}</td>
			</tr>
		{/each}
	</tbody>
</table>
