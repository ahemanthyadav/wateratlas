<script lang="ts">
	import StatusChip from '$lib/components/StatusChip.svelte';
	import { dataUrl } from '$lib/data';
	import { monthYear, num } from '$lib/format';
	import { KR_TITLE, LINKS, type KrBrief, type KrStatus } from '$lib/intl/kr';
	import KrOutletNote from '$lib/intl/kr/KrOutletNote.svelte';

	let { data } = $props();
	const a = $derived(data.a);
	const kr = $derived(data.kr);
	const list = $derived(a.plants ?? []);
	const local = $derived(list.filter((p) => !p.kwater));
	const kwater = $derived(list.filter((p) => p.kwater));
	const levels: KrStatus[] = ['act', 'watch', 'ok', 'unknown'];
	const n = $derived({ act: a.n_act, watch: a.n_watch, ok: a.n_ok, unknown: a.n_unknown });
	let only: KrStatus | '' = $state('');
	const keep = (p: KrBrief) => !only || p.status === only;
	const short = (xs: string[] | undefined, max = 3) =>
		xs?.length ? xs.slice(0, max).join(', ') + (xs.length > max ? ` +${xs.length - max}` : '') : '';
	const place = $derived(a.whole ? a.en : `${a.en}, ${a.province}`);
</script>

<svelte:head>
	<title>{a.en} drinking water · South Korea · Water Atlas</title>
	<meta name="description" content="Legally required monthly tests at the {a.n_plants} water treatment {a.n_plants === 1 ? 'plant' : 'plants'} of {place}, South Korea: lead, arsenic, nitrate, E. coli and more. Measured at the plant, not the tap." />
</svelte:head>

<p class="crumbs"><a href="/international">Countries</a> › <a href="/kr">South Korea</a> › {a.en}</p>
<p class="eyebrow">{a.whole ? 'Metropolitan area' : 'City / county'} · <span lang="ko">{a.whole ? a.ko : `${a.province_ko} ${a.ko}`}</span></p>
<h1>{a.en}</h1>
<p class="sub">
	{#if !a.whole}{a.province} · {/if}{a.n_local ? `${a.n_local} treatment ${a.n_local === 1 ? 'plant' : 'plants'} run by the local government` : 'No plant run by the local government in the file'}{#if a.n_kwater}{a.n_local ? ', ' : ' · '}{a.n_kwater} K-water {a.n_kwater === 1 ? 'plant' : 'plants'} standing here{/if}
</p>

<KrOutletNote compact />

<div class="tiles four">
	{#each levels as l (l)}
		<button class="tile {l}" class:on={only === l} onclick={() => (only = only === l ? '' : l)} aria-pressed={only === l}>
			<b>{n[l]}</b><span>{KR_TITLE[l].toLowerCase()}</span>
		</button>
	{/each}
</div>
<p class="note">Each plant has its own report. Counts are not a score for the area. {#if only}Showing only “{KR_TITLE[only].toLowerCase()}”. <button class="link" onclick={() => (only = '')}>Show all</button>{/if}</p>

{#snippet plants(xs: KrBrief[])}
	<ul class="pl">
		{#each xs.filter(keep) as p (p.id)}
			<li>
				<div class="top">
					<a href="/kr/plant/{p.id}"><b>{p.en}</b> <span lang="ko">{p.name}</span></a>
					<StatusChip status={p.status} />
				</div>
				<p class="meta">
					{p.source ? p.source[0].toUpperCase() + p.source.slice(1) : ''}{#if p.capacity} · capacity {num(p.capacity)} m³ a day{/if}{#if p.last} · latest test {monthYear(p.last)}{/if}
				</p>
				{#if p.act?.length}<p class="why act">Over a health-based limit: {short(p.act)}</p>{/if}
				{#if p.watch?.length}<p class="why">Worth knowing: {short(p.watch)}</p>{/if}
			</li>
		{/each}
	</ul>
{/snippet}

{#if local.length}
	<h2>Plants run by {a.en}</h2>
	<p class="note">Largest first, by design capacity.{#if a.whole} The metropolitan government runs these plants for the whole area; some stand outside its boundary.{/if}</p>
	{@render plants(local)}
{/if}

{#if kwater.length}
	<h2>K-water plants standing in {a.en}</h2>
	<p class="note">
		K-water’s multi-regional plants (<span lang="ko">광역상수도</span>) sell treated water to several local governments,
		so a plant standing here may supply other places, and this area may get water from K-water plants elsewhere.
	</p>
	{@render plants(kwater)}
{/if}

<h2>What you can do</h2>
<ul>
	<li>Find out which plant supplies your home: ask {a.whole ? `${a.en}’s waterworks headquarters` : `${a.en}’s waterworks office`} (<span lang="ko">상수도사업본부 / 수도사업소</span>).</li>
	<li>Ask for a free test of your own tap through the government’s tap-water check scheme (<span lang="ko">수돗물 안심확인제</span>), on <a href={LINKS.ilovewater} target="_blank" rel="noopener">ilovewater.or.kr</a> (in Korean).</li>
	<li>See the national waterworks information system, <a href={LINKS.waternow} target="_blank" rel="noopener">waternow.go.kr</a> (in Korean).</li>
</ul>

<p class="note" style="margin-top:22px">
	Data: K-water, legal water-quality tests at treatment plants (data.go.kr), {monthYear(kr.file_start)} to {monthYear(kr.data_through)}.
	<a href={dataUrl(`intl/kr/area/${a.id}.json`)}>This list as JSON</a> ·
	<a href="/kr">How the bottom line is decided</a> ·
	<a href="/corrections">Report an error</a>
</p>

<style>
	.tiles.four { grid-template-columns: repeat(4, 1fr); }
	@media (max-width: 560px) { .tiles.four { grid-template-columns: 1fr 1fr; } }
	button.tile { text-align: left; font: inherit; color: inherit; cursor: pointer; }
	button.tile.on { outline: 2px solid var(--accent); }
	.tile.unknown b { color: var(--unknown); }
	button.link { background: none; border: none; padding: 0; color: var(--accent); cursor: pointer; font: inherit; text-decoration: underline; }
	.pl { list-style: none; padding: 0; }
	.pl li { border-bottom: 1px solid var(--line); padding: 9px 0; margin: 0 !important; }
	.top { display: flex; justify-content: space-between; gap: 10px; align-items: center; }
	.pl p { margin: 3px 0 0; font-size: 13.5px; }
	.why.act { color: var(--act-ink); }
</style>
