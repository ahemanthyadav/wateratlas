<script lang="ts">
	import type { Meta } from '$lib/types';
	import { live } from '$lib/intl/countries';
	let { meta }: { meta: Meta } = $props();
	const cols: [string, [string, string][]][] = [
		['Countries', [['/', 'United States'], ...live().map((c): [string, string] => [`/${c.cc}`, c.name]), ['/international', 'How countries compare']]],
		['Explore', [['/map', 'Map'], ['/states', 'US states'], ['/changes', 'What’s new (US)'], ['/contaminants', 'Contaminants'], ['/wells', 'Private wells']]],
		['Data and method', [['/about', 'Sources and method'], ['/data', 'Download the data'], ['/corrections', 'Report an error']]]
	];
</script>

<footer>
	<div class="in">
		<div class="cols">
			{#each cols as [head, links] (head)}
				<nav aria-label={head}>
					<h2>{head}</h2>
					<ul>{#each links as [href, label] (href)}<li><a {href}>{label}</a></li>{/each}</ul>
				</nav>
			{/each}
		</div>
		<p class="fine">
			Water Atlas reports public government records. It is not health advice: a record of a problem does not mean your
			water is unsafe, and no record does not mean it is safe. US data through {meta.sdwis_asof}; built {meta.built}.
		</p>
	</div>
</footer>

<style>
	footer { border-top: 3px solid var(--accent); background: var(--band); margin-top: 48px; }
	.in { max-width: 1040px; margin: 0 auto; padding: 28px 20px 34px; }
	.cols { display: grid; grid-template-columns: repeat(3, 1fr); gap: 20px; }
	h2 { font-size: 15px; margin: 0 0 8px; }
	ul { list-style: none; padding: 0; margin: 0; }
	li { margin: 0 0 6px; }
	a { color: var(--ink); font-size: 14.5px; }
	.fine { margin: 22px 0 0; padding-top: 16px; border-top: 1px solid var(--line); color: var(--muted); font-size: 13.5px; max-width: 760px; }
	@media (max-width: 640px) { .cols { grid-template-columns: 1fr 1fr; } }
</style>
