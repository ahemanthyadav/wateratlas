<script lang="ts">
	import { BOIL_TEXT } from '$lib/contaminants';
	let { data } = $props();
	const c = $derived(data.contaminant);
</script>

<svelte:head>
	<title>{c.name} in drinking water · Water Atlas</title>
	<meta name="description" content={c.short} />
</svelte:head>

<p class="crumbs"><a href="/contaminants">Contaminants</a></p>
<h1>{c.name}</h1>
<p class="sub">{c.short}</p>

<h2>What it is</h2>
<p>{c.what}</p>
<h2>Where it comes from</h2>
<p>{c.where}</p>
<h2>Health effects</h2>
<p>{c.health}</p>
<h2>The legal limit</h2>
<p>{c.limit}</p>

<h2>What you can do</h2>
<ul>{#each c.doNow as d (d)}<li>{d}</li>{/each}</ul>
<div class="callout" class:bad={c.boil === 'worse'} class:ok={c.boil === 'helps'}><b>Boiling:</b> {BOIL_TEXT[c.boil]}</div>
<h2>Filters</h2>
<p>{c.filters}</p>
<p class="note">Look for the certification mark and the specific contaminant on the packaging; “certified to NSF/ANSI 53” alone does not mean it covers this one. Change cartridges on schedule.</p>

<h2>More</h2>
<p><a href={c.more.url} target="_blank" rel="noopener">{c.more.label}</a> · <a href="https://www.epa.gov/ground-water-and-drinking-water/safe-drinking-water-hotline" target="_blank" rel="noopener">Ask EPA a drinking water question</a></p>
<p class="note">General information based on EPA and CDC guidance, not medical advice. If you have health concerns, talk to your doctor or local health department.</p>
