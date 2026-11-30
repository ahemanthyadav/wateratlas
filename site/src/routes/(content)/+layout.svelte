<script lang="ts">
	import Footer from '$lib/components/Footer.svelte';
	let { children, data } = $props();
</script>

<main id="main" class="page">
	{@render children()}
</main>
<Footer meta={data.meta} />

<style>
	.page { max-width: 800px; margin: 0 auto; padding: 34px 20px 20px; }
	.page :global(li) { margin-bottom: 6px; }
	/* Sections read as a document: a rule above each main heading. */
	.page > :global(h2) { border-top: 1px solid var(--line); padding-top: 24px; margin-top: 36px; }
	.page > :global(h1 + p), .page > :global(h1 + .sub) { font-size: 18.5px; line-height: 1.5; color: var(--muted); }
</style>
