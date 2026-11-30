<script lang="ts">
	import Map from '$lib/components/Map.svelte';
	let { children } = $props();
</script>

<div class="app">
	<main id="main" class="panel">
		{@render children()}
	</main>
	<div class="mapwrap"><Map /></div>
</div>

<style>
	.app { display: grid; grid-template-columns: minmax(380px, 520px) 1fr; height: calc(100dvh - var(--header-h)); background: var(--bg); }
	.panel { overflow-y: auto; padding: 18px 20px 40px; border-right: 1px solid var(--line); }
	.mapwrap { min-height: 0; min-width: 0; }
	@media (max-width: 800px) {
		.app { grid-template-columns: 1fr; grid-template-rows: 30dvh 1fr; }
		.mapwrap { grid-row: 1; }
		.panel { grid-row: 2; border-right: 0; border-top: 1px solid var(--line); padding: 14px 16px 32px; }
	}
</style>
