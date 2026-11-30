<script lang="ts">
	import { STATE_NAMES } from '$lib/labels';
	const states = Object.entries(STATE_NAMES).sort((a, b) => a[1].localeCompare(b[1]));
</script>

<svelte:head>
	<title>Browse by state · Water Atlas</title>
	<meta name="description" content="Drinking water figures for every county, as tables, state by state." />
</svelte:head>

<h1>Browse by state</h1>
<p>The same figures as the map, as tables.</p>
<ul class="grid">
	{#each states as [code, name] (code)}<li><a href="/state/{code}">{name}</a></li>{/each}
</ul>

<style>
	.grid { list-style: none; padding: 0; columns: 3 180px; }
</style>
