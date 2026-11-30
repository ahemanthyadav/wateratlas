<script lang="ts">
	import StatusBanner from '$lib/components/StatusBanner.svelte';
	import StatusIcon from '$lib/components/StatusIcon.svelte';
	import { dataUrl } from '$lib/data';
	import { longDate, monthYear, num } from '$lib/format';
	import { CLASS_TEXT, LINKS, krVerdict, limitText, valueText } from '$lib/intl/kr';
	import KrCard from '$lib/intl/kr/KrCard.svelte';
	import KrOutletNote from '$lib/intl/kr/KrOutletNote.svelte';

	let { data } = $props();
	const p = $derived(data.p);
	const kr = $derived(data.kr);
	const v = $derived(krVerdict(p, kr));
	const ORDER = { act: 0, watch: 1, ok: 2, unknown: 4 } as const;
	const rank = (l: string | undefined) => (l ? ORDER[l as keyof typeof ORDER] : 3);
	const cards = $derived([...p.cards].sort((a, b) => rank(a.level) - rank(b.level)));
	const failed = $derived(p.failed ?? []);
	const where = $derived(p.area ? (p.area.whole ? p.area.en : `${p.area.en}, ${p.area.province}`) : '');
	const description = $derived(
		`${p.en} (${p.name}) water treatment plant${where ? `, ${where}` : ''}, South Korea: ${v.title.toLowerCase()}. ` +
		'Legally required monthly tests for lead, arsenic, nitrate, E. coli and more, measured at the plant.'
	);
</script>

<svelte:head>
	<title>{p.en} treatment plant{p.area ? ` · ${p.area.en}` : ''} · South Korea · Water Atlas</title>
	<meta name="description" content={description} />
</svelte:head>

<p class="crumbs">
	<a href="/international">Countries</a> › <a href="/kr">South Korea</a>
	{#if p.area}› <a href="/kr/area/{p.area.id}">{p.area.en}</a>{/if}
</p>

<p class="eyebrow">Treatment plant report · <span lang="ko">정수장</span></p>
<h1>{p.en} <span class="ko" lang="ko">{p.name}</span></h1>
<p class="sub">
	{p.kwater ? 'K-water multi-regional plant' : `Run by ${p.supplier_en}`}{#if p.location} · stands in <span lang="ko">{p.location}</span>{/if}{#if p.capacity} · capacity {num(p.capacity)} m³ a day{/if}
</p>

<KrOutletNote compact />

<StatusBanner verdict={v} />

<h2 id="quality">What’s in the water</h2>
<p class="note">
	Each card shows the latest monthly result at the plant, its date and the Korean legal limit, with the highest result
	between {monthYear(kr.window_start)} and {monthYear(kr.data_through)} where it differs. A result equal to the limit meets
	it. A value of 0 is what the file reports, usually meaning below what the laboratory could measure.
</p>
<div class="grid">
	{#each cards as c (c.key)}<KrCard card={c} />{/each}
</div>

<h2>What you can do</h2>
<ul>
	<li>Check that this plant supplies you: {#if p.kwater}K-water sells this plant’s water to local governments, so ask your city or county waterworks office (<span lang="ko">상수도사업본부 / 수도사업소</span>) which plants feed your area. K-water’s own site: <a href={LINKS.kwater} target="_blank" rel="noopener">kwater.or.kr</a> (in Korean).{:else}ask the waterworks office of {p.area?.en ?? p.supplier_en} (<span lang="ko">상수도사업본부 / 수도사업소</span>), which runs it; many areas get water from more than one plant.{/if}</li>
	<li>Have your own tap tested for free through the government’s tap-water check scheme (<span lang="ko">수돗물 안심확인제</span>): apply on <a href={LINKS.ilovewater} target="_blank" rel="noopener">ilovewater.or.kr</a> or by phone to your local waterworks office (in Korean). The basic test covers items such as turbidity, pH, residual chlorine, iron, copper and zinc; ask if you want lead tested.</li>
	<li>For more detailed results and what the standards mean, see the national waterworks information system, <a href={LINKS.waternow} target="_blank" rel="noopener">waternow.go.kr</a> (in Korean).</li>
	<li>If a result is over a limit, the local government that runs the water supply decides what must be done. Notices come from your city or county waterworks office.</li>
</ul>

<h2>More about this plant</h2>

<details class="section" open>
	<summary>About the plant</summary>
	<div class="inner">
		<dl class="facts">
			<dt>Run by</dt><dd>{p.supplier_en} <span lang="ko" class="meta">{p.supplier}</span></dd>
			{#if p.area}<dt>Listed under</dt><dd><a href="/kr/area/{p.area.id}">{where}</a>{#if p.kwater} (where it stands){/if}</dd>{/if}
			<dt>Stands in</dt><dd>{#if p.location}<span lang="ko">{p.location}</span>{#if p.location_area} ({p.location_area.en}, {p.location_area.province}){/if}{:else}Not given in the file{/if}</dd>
			<dt>Raw water</dt><dd>{p.source ? p.source[0].toUpperCase() + p.source.slice(1) : 'Not recorded'} {#if p.source_ko}<span lang="ko" class="meta">{p.source_ko}</span>{/if}</dd>
			{#if p.capacity}<dt>Design capacity</dt><dd>{num(p.capacity)} m³ a day</dd>{/if}
			<dt>Monthly tests</dt><dd>{p.n_samples}, {longDate(p.first)} to {longDate(p.last)}</dd>
			<dt>Parameters tested</dt><dd>{p.n_params} ({p.n_health} health-based)</dd>
		</dl>
		<p class="note">The file does not say how many people a plant supplies. Design capacity is a rough guide to its size. The English name is an approximate romanization.</p>
	</div>
</details>

{#if failed.length}
	<details class="section" open>
		<summary>Results over a limit <small>{failed.length}</small></summary>
		<div class="inner">
			<table class="failed">
				<thead><tr><th>Date</th><th>Parameter</th><th class="n">Result</th><th>Limit</th></tr></thead>
				<tbody>
					{#each failed as f (f.date + f.key)}
						<tr>
							<td>{longDate(f.date)}</td>
							<td><StatusIcon tone={f.cls === 'health' ? 'act' : 'watch'} size={14} /> {f.en} <span class="meta">{CLASS_TEXT[f.cls]}</span></td>
							<td class="n">{valueText(f)}</td>
							<td>{limitText(f)}</td>
						</tr>
					{/each}
				</tbody>
			</table>
			<p class="note">A test result, not a legal violation. Later results for the same parameter are in its card above.</p>
		</div>
	</details>
{/if}

<details class="section">
	<summary>How the bottom line is decided</summary>
	<div class="inner"><p>{kr.status_rule}</p></div>
</details>

<p class="note" style="margin-top:22px">
	Data: K-water, legal water-quality tests at treatment plants (data.go.kr, no restriction on use), {monthYear(kr.file_start)} to {monthYear(kr.data_through)}.
	<a href={dataUrl(`intl/kr/plant/${p.id}.json`)}>This record as JSON</a> ·
	<a href="/kr">About the South Korea section</a> ·
	<a href="/corrections">Report an error</a>
</p>

<style>
	.ko { font-weight: 400; color: var(--muted); font-size: 0.6em; }
	.grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); gap: 10px; margin: 10px 0 4px; }
	.failed { width: 100%; border-collapse: collapse; font-size: 13.5px; }
	.failed td, .failed th { padding: 5px 6px; border-bottom: 1px solid var(--line); text-align: left; vertical-align: top; }
	.failed .n { text-align: right; white-space: nowrap; }
</style>
