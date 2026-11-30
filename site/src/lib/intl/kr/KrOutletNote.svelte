<script lang="ts">
	// Shown on every South Korea page: these results are at the treatment plant, not the tap.
	let { compact = false }: { compact?: boolean } = $props();
</script>

<aside class="outlet" class:compact>
	<b>Measured at the treatment plant, not at your tap.</b>
	{#if compact}
		These are legally required tests of treated water as it leaves the plant (<span lang="ko">정수장</span>).
		Pipes, tanks and taps between the plant and your home are not reflected.
	{:else}
		Every result in this section is a legally required test of treated water as it leaves a treatment plant
		(<span lang="ko">정수장</span>). Water can change on its way to you: lead and copper come mainly from pipes and taps
		inside buildings, and apartment buildings often store water in their own tanks. None of that shows up here. Local
		governments also test water in the pipe network and at consumers’ taps; those results are not in the file this
		section uses.
	{/if}
</aside>

<style>
	.outlet { background: var(--info-bg); border: 1px solid var(--line); border-left: 4px solid var(--accent); border-radius: var(--radius); padding: 10px 14px; margin: 10px 0 14px; font-size: 14.5px; }
	.outlet.compact { font-size: 13.5px; padding: 8px 12px; }
</style>
