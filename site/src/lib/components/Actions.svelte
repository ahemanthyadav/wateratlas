<script lang="ts">
	import type { SystemFlags } from '$lib/types';
	// "What can I do" - shown on every utility page.
	let { system: s, name }: { system: SystemFlags; name: string } = $props();
</script>

<section class="actions">
	<h2 id="actions">What you can do</h2>
	<ul>
		<li>
			<b>Read the annual water-quality report.</b> Every community utility must publish one by 1 July each year
			(a “Consumer Confidence Report”). Search for “{name} water quality report”, or call{#if s.phone}&nbsp;{s.phone}{:else} the utility{/if} and ask for it.
		</li>
		<li>
			<b>Test your own tap for lead.</b> Utility results describe a sample of homes, not yours.
			Ask the utility or your health department about free testing. <a href="/contaminants/lead">More about lead</a>.
		</li>
		{#if s.mcl5_n || s.pfas_over || s.lead_over}
			<li>
				<b>Consider a certified filter while the problem is fixed.</b> Match the filter to the contaminant: a carbon
				pitcher does not remove arsenic or nitrate. Each <a href="/contaminants">contaminant page</a> says which
				certification to look for.
			</li>
		{/if}
		<li>
			<b>Ask the utility directly.</b> They must tell customers about violations and what they are doing about them.
			EPA also answers questions through its <a href="https://www.epa.gov/ground-water-and-drinking-water/safe-drinking-water-hotline" target="_blank" rel="noopener">drinking water contact form</a>.
		</li>
	</ul>
</section>

<style>
	.actions ul { list-style: none; padding: 0; margin: 0; display: grid; gap: 8px; }
	.actions li { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); padding: 12px 14px; font-size: 14.5px; }
</style>
