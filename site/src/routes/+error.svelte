<script lang="ts">
	import { page } from '$app/state';
</script>

<svelte:head><title>{page.status === 404 ? 'Not found' : 'Something went wrong'} · Water Atlas</title></svelte:head>
<main id="main" class="err">
	<h1>{page.status === 404 ? 'We could not find that page' : 'Something went wrong'}</h1>
	<p>{page.error?.message}</p>
	<p><a href="/">Check an address</a> · <a href="/map">Open the map</a></p>
</main>

<style>
	.err { max-width: 560px; margin: 60px auto; padding: 0 16px; }
</style>
