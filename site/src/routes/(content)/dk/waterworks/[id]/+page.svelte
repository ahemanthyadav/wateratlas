<script lang="ts">
	import StatusBanner from '$lib/components/StatusBanner.svelte';
	import StatusIcon from '$lib/components/StatusIcon.svelte';
	import { dataUrl } from '$lib/data';
	import { longDate, monthYear, num } from '$lib/format';
	import { CLASS_TEXT, GSTATUS_TEXT, LINKS, SITE_TEXT, TYPE_LABEL, dkVerdict, valueText } from '$lib/intl/dk';
	import DkCard from '$lib/intl/dk/DkCard.svelte';
	import DkMixNote from '$lib/intl/dk/DkMixNote.svelte';

	let { data } = $props();
	const w = $derived(data.w);
	const dk = $derived(data.dk);
	const v = $derived(dkVerdict(w, dk.window_start));
	const ORDER = { act: 0, watch: 1, ok: 2, unknown: 3 } as const;
	const cards = $derived([...w.cards].sort((a, b) => ORDER[a.level ?? 'unknown'] - ORDER[b.level ?? 'unknown']));
	const others = $derived(w.others ?? []);
	const lead = $derived(w.lead);
	const leadOver = $derived(!!lead && !lead.below_detection && lead.value > 5);
	const description = $derived(
		`${w.name} (${w.muni.name} Municipality) drinking-water test results: ${v.title.toLowerCase()}. ` +
		'Nitrate, PFAS, pesticides, arsenic, E. coli and more, from GEUS’s Jupiter database.'
	);
</script>

<svelte:head>
	<title>{w.name} · {w.muni.name} · Denmark · Water Atlas</title>
	<meta name="description" content={description} />
</svelte:head>

<p class="crumbs">
	<a href="/international">Countries</a> › <a href="/dk">Denmark</a> ›
	<a href="/dk/municipality/{w.muni.code}">{w.muni.name}</a>
</p>

<p class="eyebrow">Waterworks report</p>
<h1>{w.name}</h1>
<p class="sub">
	{w.type === 'private' ? 'Private (consumer-owned) waterworks' : w.type === 'public' ? 'Public waterworks' : 'Waterworks'}
	in {w.muni.name} Municipality{w.region ? `, Region ${w.region}` : ''}{#if w.m3} · pumped {num(w.m3)} m³ in {w.m3_year}{/if}
</p>

<DkMixNote compact />

<StatusBanner verdict={v} />

<h2 id="quality">What’s in the water</h2>
<p class="note">
	Each card shows the latest result GEUS holds for this waterworks, its date, and the Danish legal limit. Samples are taken
	in the pipe network or at consumers’ taps; GEUS’s status says whether the latest sample is over the limit and whether an
	earlier one was. Click a value for GEUS’s full time series.
</p>
<div class="grid">
	{#each cards as c (c.key)}<DkCard card={c} pfasSumThrough={dk.pfas_sum_through} />{/each}
</div>

<section class="box lead">
	<h3><StatusIcon tone={lead ? (leadOver ? 'watch' : 'ok') : 'unknown'} size={20} /> Lead <span class="da" lang="da">Bly</span></h3>
	{#if lead}
		<p>
			Latest result: <b>{lead.below_detection ? `below ${lead.value} µg/l (not detected)` : `${lead.value} µg/l`}</b>,
			{longDate(lead.date)}, {SITE_TEXT[lead.site]}. Limit at the tap: 5 µg/l.
			{#if lead.n > 1}{lead.n} lead results since {monthYear(dk.window_start)}{#if lead.n_over}, {lead.n_over} of them over 5 µg/l{/if}.{/if}
		</p>
	{:else}
		<p>No lead result for this waterworks since {monthYear(dk.window_start)}.</p>
	{/if}
	<p class="note">
		Lead does not set the bottom line above. Lead comes mainly from pipes and taps inside buildings, so a tap sample says more
		about that building than about the waterworks, and under Danish rules a failure caused by a building’s own pipes is the
		owner’s responsibility. The waterworks or the municipality can tell you whether lead pipes are a concern where you live.
	</p>
</section>

<h2>What you can do</h2>
<ul>
	<li>Check that this is your waterworks: your water bill usually names it. If not, ask <a href="/dk/municipality/{w.muni.code}">{w.muni.name} Municipality</a>, which supervises drinking water locally.</li>
	{#if w.www}<li>Read the waterworks’ own information, including any current notices: <a href={w.www} target="_blank" rel="noopener">{w.www.replace(/^https?:\/\//, '').replace(/\/$/, '')}</a>.</li>{/if}
	<li>See every sample on record in GEUS’s own <a href={w.geus_url ?? LINKS.geusCheck} target="_blank" rel="noopener" lang="da">Jupiter page for this waterworks</a>, or <a href={LINKS.geusCheck} target="_blank" rel="noopener" lang="da">Tjek din vandkvalitet</a>.</li>
	<li>If a result is over a limit, the municipality decides, with the health authority (Styrelsen for Patientsikkerhed), whether the water is a health risk and what the waterworks must do. Boil-water and other notices come from the waterworks or the municipality.</li>
	<li>What the limits mean: the Danish Environmental Protection Agency’s <a href="https://eng.mst.dk/water/drinking-water" target="_blank" rel="noopener">drinking-water pages</a>{#if w.cards.some((c) => c.key === 'pfas' && c.rows?.length)} and its <a href="https://mst.dk/borger/sundhed-og-kemi/kend-kemikalierne/bliv-klogere-paa-pfas" target="_blank" rel="noopener" lang="da">PFAS questions and answers</a>{/if}.</li>
</ul>

<h2>More about this waterworks</h2>

<details class="section" open>
	<summary>About the waterworks</summary>
	<div class="inner">
		<dl class="facts">
			<dt>Type</dt><dd>{TYPE_LABEL[w.type ?? ''] ?? 'Not recorded'}</dd>
			<dt>Stands in</dt><dd><a href="/dk/municipality/{w.muni.code}">{w.muni.name} Municipality</a>{w.region ? `, Region ${w.region}` : ''}</dd>
			<dt>Water source</dt><dd>{w.water ? w.water[0].toUpperCase() + w.water.slice(1) : 'Not recorded'}</dd>
			{#if w.m3}<dt>Water pumped</dt><dd>{num(w.m3)} m³ in {w.m3_year}{#if w.permit_m3} (permit: {num(w.permit_m3)} m³ a year){/if}</dd>{/if}
			{#if w.control}<dt>Control programme</dt><dd lang="da">{w.control}</dd>{/if}
			<dt>Latest sample</dt><dd>{w.last ? longDate(w.last) : 'None on record'}</dd>
			<dt>Jupiter plant ID</dt><dd>{w.id}</dd>
		</dl>
		<p class="note">GEUS does not publish how many people each waterworks supplies. The amount of water pumped is a rough guide to its size.</p>
	</div>
</details>

{#if others.length}
	<details class="section">
		<summary>Other results on record <small>{others.length}</small></summary>
		<div class="inner">
			<table class="others">
				<thead><tr><th>Substance</th><th class="n">Latest</th><th>Date</th><th>Limit</th><th>GEUS status</th></tr></thead>
				<tbody>
					{#each others as r (r.src + r.key)}
						<tr class={r.level ?? ''}>
							<td>{#if r.level === 'watch' || r.level === 'act'}<StatusIcon tone={r.level} size={14} /> {/if}{r.en} <span class="meta" lang="da">{r.da}</span></td>
							<td class="n">{#if r.series_url}<a href={r.series_url} target="_blank" rel="noopener">{valueText(r)}</a>{:else}{valueText(r)}{/if}</td>
							<td>{monthYear(r.date)}</td>
							<td>{r.lim_text ?? ''} <span class="meta">{CLASS_TEXT[r.eff_cls]}</span></td>
							<td class="meta">{GSTATUS_TEXT[r.gstatus]}</td>
						</tr>
					{/each}
				</tbody>
			</table>
			<p class="note">
				“No legal limit” substances are natural minerals or by-products that Danish law does not limit; GEUS may still mark
				them against a Danish guideline value, which we do not count. Indicator limits signal water-quality or treatment
				problems and are not health limits.
			</p>
		</div>
	</details>
{/if}

<details class="section">
	<summary>How the bottom line is decided</summary>
	<div class="inner"><p>{dk.status_rule}</p></div>
</details>

<p class="note" style="margin-top:22px">
	Data: GEUS, Jupiter database (CC BY 4.0), extract of {longDate(dk.extract_date)}.
	<a href={dataUrl(`intl/dk/waterworks/${w.id}.json`)}>This record as JSON</a> ·
	<a href="/dk">About the Denmark section</a> ·
	<a href="/corrections">Report an error</a>
</p>

<style>
	.grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); gap: 10px; margin: 10px 0 4px; }
	.lead h3 { display: flex; align-items: center; gap: 8px; margin: 0 0 6px; font-size: 15.5px; }
	.lead .da { font-weight: 400; color: var(--muted); font-size: 13px; }
	.others { width: 100%; border-collapse: collapse; font-size: 13.5px; }
	.others td, .others th { padding: 5px 6px; border-bottom: 1px solid var(--line); text-align: left; vertical-align: top; }
	.others .n { text-align: right; white-space: nowrap; }
</style>
