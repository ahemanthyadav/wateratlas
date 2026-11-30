<script lang="ts">
	// Drop-in postcode results for a country's search box: <PostcodeHits cc="fr" {q} bind:matched />.
	// Shows nothing unless the text looks like that country's postcode.
	import { loadPostcodes, lookup, type PostcodeFile } from '$lib/intl/postcode';
	let { cc, q, matched = $bindable(false) }: { cc: string; q: string; matched?: boolean } = $props();

	let file = $state.raw<PostcodeFile | null>(null);
	$effect(() => {
		// Only fetch the file once the visitor types something with a digit in it.
		if (!file && /\d/.test(q)) loadPostcodes(cc).then((f) => (file = f));
	});
	const hit = $derived(file ? lookup(file, q) : null);
	// Only a postcode that leads somewhere counts: a code that merely looks like one (e.g. a
	// 5-digit Spanish municipality code) falls through to the country's normal results.
	$effect(() => { matched = !!hit && hit.targets.length > 0; });
</script>

{#if hit && file && hit.targets.length}
	<div class="pc" role="status">
		{#if hit.targets.length}
			<p class="head">{file.name[0].toUpperCase() + file.name.slice(1)} <b>{hit.code}</b>{hit.targets.length > 1 ? ` covers ${hit.targets.length} places:` : ':'}</p>
			<ul>
				{#each hit.targets as [href, label, note] (href)}
					<li><a {href}><b>{label}</b>{#if note}{' '}<span class="meta">{note}</span>{/if}</a></li>
				{/each}
			</ul>
			{#if file.note}<p class="note">{file.note}</p>{/if}
		{:else}
			<p class="note">No area is known for {file.name} {hit.code}. Check the number, or search by place name.</p>
		{/if}
	</div>
{/if}

<style>
	.pc { margin: 6px 0 0; }
	.head { margin: 0 0 4px; font-size: 14.5px; }
	ul { list-style: none; padding: 0; margin: 0; border: 1px solid var(--line); border-radius: var(--radius); background: var(--surface); }
	li + li { border-top: 1px solid var(--line); }
	a { display: block; padding: 8px 12px; color: var(--ink); text-decoration: none; }
	a:hover { background: var(--band); }
</style>
