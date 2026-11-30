<script lang="ts">
	// Like StatusChip, plus the fourth, non-US state "No recent tests".
	import StatusIcon from '$lib/components/StatusIcon.svelte';
	import { DK_SHORT, type DkStatus } from '$lib/intl/dk';
	let { status }: { status: DkStatus } = $props();
</script>

<span class="chip {status}"><StatusIcon tone={status} size={14} />{DK_SHORT[status]}</span>

<style>
	.chip { display: inline-flex; align-items: center; gap: 5px; font-size: 12.5px; font-weight: 600; padding: 3px 9px 3px 6px; border-radius: 999px; white-space: nowrap; }
	.ok { background: var(--ok-bg); color: var(--ok-ink); }
	.watch { background: var(--watch-bg); color: var(--watch-ink); }
	.act { background: var(--act-bg); color: var(--act-ink); }
	.unknown { background: var(--info-bg); color: var(--muted); }
</style>
