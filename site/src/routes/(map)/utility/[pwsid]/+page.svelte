<script lang="ts">
	import { untrack } from 'svelte';
	import Actions from '$lib/components/Actions.svelte';
	import LeadChart from '$lib/components/LeadChart.svelte';
	import QualityCard from '$lib/components/QualityCard.svelte';
	import StatusBanner from '$lib/components/StatusBanner.svelte';
	import Timeline from '$lib/components/Timeline.svelte';
	import ViolationList from '$lib/components/ViolationList.svelte';
	import { dataUrl } from '$lib/data';
	import { longDate, num, pct, plural, title } from '$lib/format';
	import { OWNER, SIZE, SOURCE, STATE_NAMES } from '$lib/labels';
	import { verdict } from '$lib/status';
	import type { Peer } from '$lib/types';
	import { ui } from '$lib/ui.svelte';

	let { data } = $props();
	const s = $derived(data.system);
	const name = $derived(title(s.name));
	const since = $derived(data.meta.recent_since);
	const sinceYear = $derived(since.slice(0, 4));
	const main = $derived(s.counties?.[0]);
	const v = $derived(verdict(s, sinceYear));

	$effect(() => {
		const { pwsid, bbox } = s;
		const fips = main?.fips;
		untrack(() => ui.showUtility(pwsid, bbox, fips));
	});
	const yours = $derived(ui.spot?.systems.includes(s.pwsid) ? ui.spot : null);

	// Most serious first; untested rows last.
	const ORDER = { act: 0, watch: 1, ok: 2, unknown: 3 } as const;
	const quality = $derived([...(s.quality ?? [])].sort((a, b) => ORDER[a.state] - ORDER[b.state]));

	const viols = $derived(s.viols ?? []);
	const recent = $derived(viols.filter((x) => (x.date ?? '') >= since || x.status === 'Unaddressed' || x.status === 'Addressed'));
	const older = $derived(viols.filter((x) => !recent.includes(x)));
	const newOnes = $derived((s.changes ?? []).filter((c) => c.hb));
	const toYear = $derived(+data.meta.sdwis_asof.slice(0, 4));
	const sourceBits = $derived(
		Object.entries(s.sources ?? {}).map(([k, n]) => `${num(n)} ${n === 1 ? k.replace(/s$/, '') : k}`).join(', ')
	);
	const where = $derived(main ? `${main.name}, ${main.state}` : (STATE_NAMES[s.state ?? ''] ?? ''));
	const description = $derived(
		`${name} water quality: ${v.title.toLowerCase()}. Serves ${num(s.pop)} people${where ? ` in ${where}` : ''}. ` +
		'Lead, PFAS, arsenic, nitrate and other contaminant levels, violations, and water source.'
	);
	const yn = (b: unknown) => (b ? 'yes' : 'no');
	const peerRows = $derived(
		([['state', s.peers?.state], ['us', s.peers?.us]] as const).filter((r): r is readonly ['state' | 'us', Peer] => !!r[1])
	);
</script>

<svelte:head>
	<title>{name} water quality{main ? ` · ${main.name}, ${main.state}` : ''} · Water Atlas</title>
	<meta name="description" content={description} />
</svelte:head>

<p class="crumbs">
	<a href="/map">Map</a>
	{#if s.state} › <a href="/state/{s.state}">{STATE_NAMES[s.state] ?? s.state}</a>{/if}
	{#if main} › <a href="/county/{main.fips}">{main.name}</a>{/if}
</p>

{#if yours}
	<div class="spot" role="status">
		<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path fill="#c0321f" d="M12 2a7 7 0 0 0-7 7c0 5 7 13 7 13s7-8 7-13a7 7 0 0 0-7-7zm0 9.5A2.5 2.5 0 1 1 12 6.5a2.5 2.5 0 0 1 0 5z" /></svg>
		<span><b>{yours.label}</b> is inside this utility’s mapped service area. Maps are approximate; your water bill is the final word.
			{#if main}<a href="/county/{main.fips}">Not your utility?</a>{/if}</span>
	</div>
{/if}

<p class="eyebrow">Water report</p>
<h1>{name}</h1>
<p class="sub">Serves {num(s.pop)} people{where ? ` · ${where}` : ''} · {SOURCE[s.src ?? '']?.split(' (')[0] ?? 'Source not reported'}</p>

<StatusBanner verdict={v} />

{#if newOnes.length}
	<div class="callout">
		<b>New in the latest EPA update:</b>
		{#each newOnes as ch, i (i)}{i ? '; ' : ' '}{title(ch.what ?? 'violation')} (reported {longDate(ch.date)}){/each}.
	</div>
{/if}

<h2 id="quality">What’s in the water</h2>
<p class="note">Each card shows what is on record for one contaminant. The bar is the measured level; the dark line is the legal limit.</p>
<div class="grid">
	{#each quality as q (q.k)}<QualityCard row={q} {sinceYear} />{/each}
</div>

<Actions system={s} {name} />

<h2>More about this utility</h2>

<details class="section" open>
	<summary>Where the water comes from</summary>
	<div class="inner">
		<dl class="facts">
			<dt>Source</dt>
			<dd>{SOURCE[s.src ?? ''] ?? 'Not reported'}{#if sourceBits} <span class="meta">({sourceBits})</span>{/if}</dd>
			{#if s.buys_from?.length}
				<dt>Buys water from</dt>
				<dd>{#each s.buys_from as b, i (i)}{i ? ', ' : ''}{#if b.page && b.pwsid}<a href="/utility/{b.pwsid}">{title(b.name)}</a>{:else}{title(b.name)}{/if}{/each}</dd>
			{/if}
			{#if s.sells_to?.length}
				<dt>Sells water to</dt>
				<dd>{#each s.sells_to as b, i (i)}{i ? ', ' : ''}{#if b.page && b.pwsid}<a href="/utility/{b.pwsid}">{title(b.name)}</a>{:else}{title(b.name)}{/if}{/each}{#if (s.sells_to_n ?? 0) > s.sells_to.length} and {num((s.sells_to_n ?? 0) - s.sells_to.length)} more{/if}</dd>
			{/if}
			<dt>Run by</dt><dd>{OWNER[s.owner ?? ''] ?? 'Not reported'}</dd>
			<dt>Size</dt><dd>{num(s.pop)} people{#if s.conns}, {num(s.conns)} connections{/if}</dd>
			{#if s.counties?.length}
				<dt>Serves</dt>
				<dd>{#each s.counties as k, i (k.fips)}{i ? ', ' : ''}<a href="/county/{k.fips}">{k.name}, {k.state}</a>{#if s.counties.length > 1} <span class="meta">(~{pct(k.share * 100)})</span>{/if}{/each}</dd>
			{/if}
			{#if s.phone}<dt>Phone</dt><dd>{s.phone}</dd>{/if}
			<dt>EPA system ID</dt><dd>{s.pwsid}</dd>
		</dl>
		{#if !s.bbox}<p class="note">This utility’s service area has not been mapped, so it is not drawn on the map.</p>{/if}
	</div>
</details>

<details class="section" open={recent.length > 0}>
	<summary>Violation history <small>{recent.length ? `${recent.length} recent or open` : `none since ${sinceYear}`}</small></summary>
	<div class="inner">
		{#if recent.length}
			<ViolationList viols={recent} />
		{:else}
			<p>No health-based violations on record since {sinceYear}.</p>
		{/if}
		{#if older.length}
			<details class="older"><summary>{num(older.length)} earlier health-based {plural(older.length, 'violation')}</summary><ViolationList viols={older} /></details>
		{/if}
		{#if s.by_year?.length}
			<h3>Every violation by year</h3>
			<Timeline rows={s.by_year} from={Math.max(1990, s.by_year[0].y)} to={toYear} />
			<p class="note">Most violations are for late or missed testing and reporting. Those matter — untested water is unknown water — but they are not findings of contamination.</p>
		{/if}
	</div>
</details>

{#if (s.lead?.length ?? 0) > 1}
	<details class="section">
		<summary>Lead results over time <small>{s.lead?.length} results</small></summary>
		<div class="inner"><LeadChart rows={s.lead ?? []} /></div>
	</details>
{/if}

{#if s.pfas?.length}
	<details class="section">
		<summary>Every PFAS chemical found <small>{s.pfas.length}</small></summary>
		<div class="inner">
			<table>
				<thead><tr><th>Chemical</th><th class="n">Highest (ppt)</th><th class="n">Found in</th><th>EPA limit</th></tr></thead>
				<tbody>
					{#each s.pfas as p (p.c)}
						<tr><td>{p.c}</td><td class="n">{p.max_ppt}</td><td class="n">{p.hits} of {p.n}</td>
							<td>{#if p.limit_ppt}{p.limit_ppt} ppt{#if p.over} — <b>exceeded</b>{/if}{:else}<span class="meta">no federal limit</span>{/if}</td></tr>
					{/each}
				</tbody>
			</table>
			<p class="note">A single sample above a limit is a finding, not a violation: compliance is judged on a yearly average and utilities have until 2029 to meet it. The bottom line above looks only at PFOA and PFOS. <a href="/contaminants/pfas">More about the limits</a>.</p>
		</div>
	</details>
{/if}

{#if peerRows.length}
	<details class="section">
		<summary>How similar systems compare</summary>
		<div class="inner">
			<p class="note">{name} is a {SIZE[s.pop_cat ?? ''] ?? ''} system. Among systems of the same size, since {sinceYear}:</p>
			<table>
				<thead><tr><th></th><th class="n">Exceeded a limit</th><th class="n">Any health-based</th><th class="n">PFAS over 4 ppt</th></tr></thead>
				<tbody>
					<tr><td><b>This system</b></td><td class="n">{yn(s.mcl5_n)}</td><td class="n">{yn(s.hb5_n)}</td><td class="n">{s.pfas_tested ? yn(s.pfas_over) : 'not tested'}</td></tr>
					{#each peerRows as [k, p] (k)}
						<tr>
							<td>{num(p.n)} in {k === 'us' ? 'the US' : (STATE_NAMES[p.state] ?? p.state)}</td>
							<td class="n">{pct(p.mcl5_pct)}</td><td class="n">{pct(p.hb5_pct)}</td>
							<td class="n">{p.pfas_tested ? `${pct(p.pfas_over_pct)} of ${num(p.pfas_tested)} tested` : '–'}</td>
						</tr>
					{/each}
				</tbody>
			</table>
			<p class="note">Percentages are shares of systems, not a ranking.</p>
		</div>
	</details>
{/if}

<p class="note" style="margin-top:22px">
	Data through {data.meta.sdwis_asof}.
	<a target="_blank" rel="noopener" href="https://echo.epa.gov/detailed-facility-report?fid={s.pwsid}&sys=SDWIS">EPA’s own record</a> ·
	<a href={dataUrl(`system/${s.pwsid}.json`)}>This record as JSON</a> ·
	<a href="/about">How the bottom line is decided</a> ·
	<a href="/corrections">Report an error</a>
</p>

<style>
	.grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(215px, 1fr)); gap: 10px; margin: 10px 0 4px; }
	.older { margin-top: 8px; }
	.older summary { cursor: pointer; color: var(--accent); margin-bottom: 6px; }
	h3 { font-size: 14.5px; }
</style>
