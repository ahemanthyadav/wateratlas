<script lang="ts">
	// A prominent "see it on the map" link; /map#<region> opens the map on that country.
	let { region, label = 'See it on the map' }: { region: string; label?: string } = $props();
</script>

<a class="maplink" href="/map#{region}">
	<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M9 4 3 6v14l6-2 6 2 6-2V4l-6 2-6-2zm0 2.2 6 2v11.6l-6-2V6.2z" fill="currentColor" /></svg>
	{label}
</a>

<style>
	.maplink { display: inline-flex; align-items: center; gap: 8px; margin: 4px 0 12px; padding: 9px 16px; border-radius: 6px; background: var(--accent); color: #fff; font-weight: 650; font-size: 15px; text-decoration: none; box-shadow: 0 2px 0 var(--accent-ink); }
	.maplink:hover { background: var(--accent-ink); color: #fff; }
</style>
