<script lang="ts">
	import { dataUrl } from '$lib/data';
	import { longDate, monthYear, num } from '$lib/format';
	import { DK_TITLE, LINKS, type DkStatus } from '$lib/intl/dk';
	import DkChip from '$lib/intl/dk/DkChip.svelte';
	import DkMixNote from '$lib/intl/dk/DkMixNote.svelte';

	let { data } = $props();
	const m = $derived(data.m);
	const dk = $derived(data.dk);
	const list = $derived(m.waterworks ?? []);
	const levels: DkStatus[] = ['act', 'watch', 'ok', 'unknown'];
	const n = $derived({ act: m.n_act, watch: m.n_watch, ok: m.n_ok, unknown: m.n_unknown });
	let only: DkStatus | '' = $state('');
	const shown = $derived(list.filter((w) => !only || w.status === only));
	const short = (xs: string[] | undefined, max = 3) =>
		xs?.length ? xs.slice(0, max).join(', ') + (xs.length > max ? ` +${xs.length - max}` : '') : '';
</script>

<svelte:head>
	<title>{m.name} Municipality drinking water · Denmark · Water Atlas</title>
	<meta name="description" content="Drinking-water test results for the {m.n_waterworks} public waterworks in {m.name} Municipality, Denmark, from GEUS’s Jupiter database." />
</svelte:head>

<p class="crumbs"><a href="/international">Countries</a> › <a href="/dk">Denmark</a> › {m.name}</p>
<p class="eyebrow">Municipality · <span lang="da">Kommune</span></p>
<h1>{m.name} Municipality</h1>
<p class="sub">{m.region ? `Region ${m.region} · ` : ''}{m.n_waterworks} public waterworks with test results {m.n_waterworks === 1 ? 'stands' : 'stand'} here</p>

<DkMixNote />

{#if m.n_waterworks}
	<div class="tiles four">
		{#each levels as l (l)}
			<button class="tile {l}" class:on={only === l} onclick={() => (only = only === l ? '' : l)} aria-pressed={only === l}>
				<b>{n[l]}</b><span>{DK_TITLE[l].toLowerCase()}</span>
			</button>
		{/each}
	</div>
	<p class="note">Each waterworks has its own report. Counts are not a score for the municipality. {#if only}Showing only “{DK_TITLE[only].toLowerCase()}”. <button class="link" onclick={() => (only = '')}>Show all</button>{/if}</p>

	<h2>Waterworks in {m.name}</h2>
	<p class="note">Largest first, by water pumped in the latest year reported.</p>
	<ul class="ww">
		{#each shown as w (w.id)}
			<li>
				<div class="top">
					<a href="/dk/waterworks/{w.id}"><b>{w.name}</b></a>
					<DkChip status={w.status} />
				</div>
				<p class="meta">
					{w.type === 'private' ? 'Private (consumer-owned)' : w.type === 'public' ? 'Public' : ''}{#if w.m3} · {num(w.m3)} m³ a year{/if}{#if w.last} · latest sample {monthYear(w.last)}{/if}
				</p>
				{#if w.act?.length}<p class="why act">Over a health-based limit: {short(w.act)}</p>{/if}
				{#if w.watch?.length}<p class="why">Worth knowing: {short(w.watch)}</p>{/if}
			</li>
		{/each}
	</ul>
{:else}
	<p class="callout">No public waterworks with drinking-water test results stand in {m.name} Municipality. Its water comes from waterworks in neighbouring municipalities; your water bill names the supplier, or ask the municipality.</p>
{/if}

{#if m.n_other_plants}
	<p class="note">{m.n_other_plants} other registered public water {m.n_other_plants === 1 ? 'plant has' : 'plants have'} no drinking-water test on record here; most are well fields (<span lang="da">kildepladser</span>) whose water is tested at the waterworks they feed.</p>
{/if}

<h2>Where to find out more</h2>
<ul>
	<li>The municipality supervises drinking water and decides what happens when a result is over a limit. Ask {m.name} Municipality which waterworks supplies your address.</li>
	<li>GEUS’s own lookup, by municipality: <a href={LINKS.geusCheck} target="_blank" rel="noopener" lang="da">Tjek din vandkvalitet</a>.</li>
	<li>The rules and what the limits mean: <a href="https://eng.mst.dk/water/drinking-water" target="_blank" rel="noopener">Danish Environmental Protection Agency</a>.</li>
</ul>

<p class="note" style="margin-top:22px">
	Data: GEUS, Jupiter database (CC BY 4.0), extract of {longDate(dk.extract_date)}.
	<a href={dataUrl(`intl/dk/municipality/${m.code}.json`)}>This list as JSON</a> ·
	<a href="/dk">How the bottom line is decided</a> ·
	<a href="/corrections">Report an error</a>
</p>

<style>
	.tiles.four { grid-template-columns: repeat(4, 1fr); }
	@media (max-width: 560px) { .tiles.four { grid-template-columns: 1fr 1fr; } }
	button.tile { text-align: left; font: inherit; color: inherit; cursor: pointer; }
	button.tile.on { outline: 2px solid var(--accent); }
	.tile.unknown b { color: var(--unknown); }
	button.link { background: none; border: none; padding: 0; color: var(--accent); cursor: pointer; font: inherit; text-decoration: underline; }
	.ww { list-style: none; padding: 0; }
	.ww li { border-bottom: 1px solid var(--line); padding: 9px 0; margin: 0 !important; }
	.top { display: flex; justify-content: space-between; gap: 10px; align-items: center; }
	.ww p { margin: 3px 0 0; font-size: 13.5px; }
	.why.act { color: var(--act-ink); }
</style>
