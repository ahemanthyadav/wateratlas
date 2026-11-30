<script lang="ts">
	import type { Verdict } from '$lib/status';
	import StatusIcon from './StatusIcon.svelte';
	let { verdict: v }: { verdict: Verdict } = $props();
</script>

<section class="banner {v.level}" aria-label="Bottom line">
	<div class="head">
		<StatusIcon tone={v.level} size={34} />
		<div>
			<p class="eyebrow">The bottom line</p>
			<p class="title">{v.title}</p>
		</div>
	</div>
	<p class="summary">{v.summary}</p>
	<ul>
		{#each v.reasons as r (r)}<li>{r}</li>{/each}
	</ul>
	{#if v.gaps.length}<p class="gaps">Not covered: {v.gaps.join('; ')}.</p>{/if}
</section>

<style>
	.banner { border-radius: var(--radius); padding: 16px 18px; margin: 14px 0 6px; border: 1px solid; }
	.ok { background: var(--ok-bg); border-color: var(--ok-line); }
	.watch { background: var(--watch-bg); border-color: var(--watch-line); }
	.act { background: var(--act-bg); border-color: var(--act-line); }
	.unknown { background: var(--info-bg); border-color: var(--line); }
	.head { display: flex; align-items: center; gap: 12px; }
	.eyebrow { margin: 0; font-size: 11.5px; letter-spacing: 0.07em; text-transform: uppercase; color: var(--muted); font-weight: 600; }
	.title { margin: 0; font-size: 22px; font-weight: 700; line-height: 1.15; letter-spacing: -0.01em; }
	.summary { margin: 12px 0 8px; }
	ul { margin: 0; padding-left: 18px; }
	li { margin-bottom: 3px; }
	.gaps { margin: 10px 0 0; font-size: 13px; color: var(--muted); }
</style>
