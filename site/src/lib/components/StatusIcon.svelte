<script lang="ts">
	import type { Tone } from '$lib/status';
	// Shape carries the meaning as well as colour: tick, triangle, octagon, question mark.
	let { tone, size = 20 }: { tone: Tone; size?: number } = $props();
</script>

<svg class="icon {tone}" width={size} height={size} viewBox="0 0 24 24" aria-hidden="true">
	{#if tone === 'ok'}
		<circle cx="12" cy="12" r="10" /><path class="mark" d="M7.5 12.5l3 3 6-6.5" />
	{:else if tone === 'watch'}
		<path d="M12 2.5l10.5 18.5h-21z" /><path class="mark" d="M12 9.5v5" /><circle class="dot" cx="12" cy="17.6" r="1.15" />
	{:else if tone === 'act'}
		<path d="M8 2h8l6 6v8l-6 6H8l-6-6V8z" /><path class="mark" d="M12 7v6" /><circle class="dot" cx="12" cy="16.6" r="1.2" />
	{:else}
		<circle cx="12" cy="12" r="10" /><path class="mark" d="M9.4 9.4a2.7 2.7 0 1 1 3.9 2.4c-.8.5-1.3 1-1.3 2" /><circle class="dot" cx="12" cy="17.2" r="1.1" />
	{/if}
</svg>

<style>
	.icon { flex: none; display: block; }
	.icon > :first-child { fill: currentColor; }
	.mark { fill: none; stroke: #fff; stroke-width: 2.2; stroke-linecap: round; stroke-linejoin: round; }
	.dot { fill: #fff; }
	.ok { color: var(--ok); } .watch { color: var(--watch); } .act { color: var(--act); } .unknown { color: var(--unknown); }
</style>
