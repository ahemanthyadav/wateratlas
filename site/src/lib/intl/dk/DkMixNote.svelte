<script lang="ts">
	import { LINKS } from '$lib/intl/dk';
	let { compact = false }: { compact?: boolean } = $props();
</script>

<div class="box mix">
	<p><b>Which waterworks supplies you?</b> Denmark publishes test results per waterworks, not maps of the streets each one
		supplies. In larger towns water from several waterworks is mixed in the pipes, so, as GEUS
		<a href={LINKS.geusCheck} target="_blank" rel="noopener" lang="da">puts it</a>, you cannot trace your tap to one waterworks.
		That is why the municipality is where you start here, not your address.</p>
	{#if !compact}
		<p>Waterworks are listed under the municipality where they stand. Large utilities pipe water across municipal borders,
			so your water may come from a waterworks listed under a neighbouring municipality. Your water bill usually names your
			supplier; otherwise your municipality (kommune) can tell you.</p>
	{/if}
</div>

<style>
	.mix { font-size: 14px; }
	.mix p { margin: 0 0 8px; }
</style>
