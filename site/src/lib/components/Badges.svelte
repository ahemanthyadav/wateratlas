<script lang="ts">
	import { badges } from '$lib/status';
	import type { SystemFlags } from '$lib/types';
	import StatusChip from './StatusChip.svelte';
	let { system }: { system: SystemFlags } = $props();
</script>

<div class="badges">
	<StatusChip status={system.status} />
	{#each badges(system) as b (b.text)}<span class="badge {b.tone}">{b.text}</span>{/each}
</div>
