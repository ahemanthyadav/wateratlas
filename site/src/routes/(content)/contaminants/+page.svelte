<script lang="ts">
	import { CONTAMINANTS } from '$lib/contaminants';
</script>

<svelte:head>
	<title>Contaminants explained · Water Atlas</title>
	<meta name="description" content="Plain-language guides to lead, PFAS, arsenic, nitrate, disinfection byproducts and other drinking water contaminants: what they are, the limits, and what a household can do." />
</svelte:head>

<h1>Contaminants explained</h1>
<p>What each one is, where it comes from, what the legal limit protects against, and what a household can do. Based on EPA and CDC guidance; not a substitute for advice from your doctor or health department.</p>
<ul class="list">
	{#each CONTAMINANTS as c (c.slug)}
		<li><a href="/contaminants/{c.slug}"><b>{c.name}</b></a><br /><span>{c.short}</span></li>
	{/each}
</ul>

<style>
	.list { list-style: none; padding: 0; }
	.list li { padding: 10px 0; border-bottom: 1px solid var(--line); }
	.list span { color: var(--muted); }
</style>
