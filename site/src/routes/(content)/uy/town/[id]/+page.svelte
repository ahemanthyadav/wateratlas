<script lang="ts">
	import StatusBanner from '$lib/components/StatusBanner.svelte';
	import StatusChip from '$lib/components/StatusChip.svelte';
	import { dataUrl } from '$lib/data';
	import { num } from '$lib/format';
	import { LINKS, uyVerdict, type UyQuarter } from '$lib/intl/uy';
	import UyCard from '$lib/intl/uy/UyCard.svelte';

	let { data } = $props();
	const t = $derived(data.town);
	const m = $derived(data.uy);
	const v = $derived(uyVerdict(t, m));
	const cards = $derived(new Map((t.cards ?? []).map((c) => [c.param, c])));
	const bacteria = $derived(m.params.filter((p) => p.grp === 'bacteria'));
	const appearance = $derived(m.params.filter((p) => p.grp === 'appearance'));
	const quarters = $derived(t.quarters ?? []);
	const cell = (q: UyQuarter, k: 'ecoli' | 'coliforms' | 'turbidity' | 'ph' | 'colour' | 'odour') => {
		const n = q[`${k}_n`] ?? 0;
		const o = q[`${k}_over`] ?? 0;
		return n ? (o ? `${o} / ${n}` : `0 / ${n}`) : '–';
	};
	const ecoliPos = $derived(quarters.filter((q) => q.ecoli_over));
</script>

<svelte:head>
	<title>{t.name} tap water: bacteria and appearance · Uruguay · Water Atlas</title>
	<meta name="description" content="{t.name}, {t.dept}: {v.title.toLowerCase()}. OSE’s results for E. coli, coliform bacteria, turbidity, pH, colour and odour. Bacteria and appearance only: no chemicals, lead or PFAS." />
</svelte:head>

<p class="crumbs"><a href="/international">Countries</a> › <a href="/uy">Uruguay</a> › {t.dept}</p>

<p class="eyebrow">Town report</p>
<h1>{t.name}</h1>
<p class="sub">
	Department of {t.dept}, Uruguay · supplied by OSE{t.loc_ose !== t.name ? ` (listed by OSE as “${t.loc_ose}”)` : ''}
</p>
<p class="callout"><b>Only bacteria and appearance are covered.</b> OSE’s open data has no results for chemicals, lead or PFAS, so this page cannot say anything about them.</p>

<StatusBanner verdict={v} />
<p class="note">A test result, not a legal violation. OSE’s data through {m.quarter_last}; {num(t.n_samples_window ?? 0)} samples from this town since {m.quarter_window}. Results have a quarter, not a date.</p>

<h2 id="quality">What’s in the water</h2>
<p class="note">Each card shows the town’s latest quarter of OSE results for one parameter and Uruguay’s legal limit (UNIT 833:2008, adopted by Decreto 375/011). OSE reports one result per sample: the least favourable when a sample was tested twice.</p>
<h3 class="grp">Bacteria</h3>
<div class="grid">
	{#each bacteria as p (p.param)}<UyCard info={p} card={cards.get(p.param)} meta={m} />{/each}
</div>
<h3 class="grp">Appearance <small>(does not change the bottom line)</small></h3>
<div class="grid">
	{#each appearance as p (p.param)}<UyCard info={p} card={cards.get(p.param)} meta={m} />{/each}
</div>

<section class="actions">
	<h2 id="actions">What you can do</h2>
	<ul>
		<li><b>Check current advice from OSE.</b> OSE runs the supply and announces any problem or advice for a town. See <a href={LINKS.ose} target="_blank" rel="noopener">ose.com.uy</a> or call OSE on 0800 1871 (*1871 from a mobile); other channels are on <a href={LINKS.oseContact} target="_blank" rel="noopener" lang="es">OSE’s contact page</a>.</li>
		<li><b>Read OSE’s own figures.</b> OSE’s <a href={LINKS.oseQuality} target="_blank" rel="noopener" lang="es">water-quality observatory</a> shows the share of samples meeting each limit and explains each parameter.</li>
		<li><b>Report a problem.</b> If your water looks, smells or tastes unusual, tell OSE. Complaints about the service can also go to the regulator, <a href={LINKS.ursea} target="_blank" rel="noopener">URSEA</a> (<span lang="es">Unidad Reguladora de Servicios de Energía y Agua</span>).</li>
		<li><b>For health questions</b>, see the <a href={LINKS.msp} target="_blank" rel="noopener">Ministry of Public Health (MSP)</a>. Water quality inside your building, including lead from old pipes, is not covered by these results.</li>
	</ul>
</section>

<h2>More about this town</h2>

<details class="section" open={ecoliPos.length > 0}>
	<summary>Results by quarter <small>{quarters.length} quarters since {t.first}</small></summary>
	<div class="inner">
		<p class="note">Results outside the limit / results, per quarter. “–” means no result that quarter.</p>
		<div class="scroll">
			<table class="qt">
				<thead><tr><th>Quarter</th><th class="n">Samples</th><th class="n">E. coli</th><th class="n">Total coliforms</th><th class="n">Turbidity</th><th class="n">pH</th><th class="n">Colour</th><th class="n">Odour</th></tr></thead>
				<tbody>
					{#each quarters as q (q.q)}
						<tr>
							<td>{q.q}</td><td class="n">{num(q.samples)}</td>
							<td class="n" class:hit={q.ecoli_over}>{cell(q, 'ecoli')}</td>
							<td class="n" class:hit={q.coliforms_over}>{cell(q, 'coliforms')}</td>
							<td class="n">{cell(q, 'turbidity')}</td><td class="n">{cell(q, 'ph')}</td>
							<td class="n">{cell(q, 'colour')}</td><td class="n">{cell(q, 'odour')}</td>
						</tr>
					{/each}
				</tbody>
			</table>
		</div>
	</div>
</details>

<details class="section">
	<summary>About this record</summary>
	<div class="inner">
		<dl class="facts">
			<dt>Town in OSE’s file</dt><dd lang="es">{t.loc_ose} ({t.dept_ose ?? t.dept})</dd>
			<dt>Samples</dt><dd>{num(t.n_samples ?? 0)} from {t.first} to {t.last}</dd>
			{#if t.labs?.length}<dt>Laboratories since {m.quarter_window}</dt><dd lang="es">{t.labs.join('; ')}</dd>{/if}
		</dl>
		<p class="note">OSE does not say where in town each sample was taken (treatment plant, network or tap). Sample identifiers in the file are pseudonymised. Water Atlas leaves out a few values that cannot be real readings (such as a pH of 251): {num(m.counts.implausible ?? 0)} in the whole file{t.cards?.some((c) => c.n_implausible) ? `, ${num(t.cards.reduce((a, c) => a + (c.n_implausible ?? 0), 0))} of them for this town` : ''}.</p>
	</div>
</details>

{#if t.nearby?.length}
	<h2>Other towns in {t.dept}</h2>
	<ul class="nearby">
		{#each t.nearby as n (n.id)}<li><a href="/uy/town/{n.id}">{n.name}</a> <StatusChip status={n.status} /></li>{/each}
	</ul>
{/if}

<p class="note" style="margin-top:22px">
	Source: OSE (Obras Sanitarias del Estado), “Calidad de agua”, Licencia de Datos Abiertos – Uruguay; summarised by Water Atlas.
	<a href={dataUrl(`intl/uy/town/${t.id}.json`)}>This record as JSON</a> ·
	<a href="/uy">How the bottom line is decided</a> ·
	<a href="/corrections">Report an error</a>
</p>

<style>
	.grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(215px, 1fr)); gap: 10px; margin: 10px 0 4px; }
	.grp { font-size: 15px; margin: 14px 0 0; }
	.grp small { font-weight: 400; color: var(--muted); }
	.actions ul { list-style: none; padding: 0; margin: 0; display: grid; gap: 8px; }
	.actions li { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); padding: 12px 14px; font-size: 14.5px; }
	.scroll { overflow-x: auto; }
	.qt { font-size: 13px; }
	.qt .hit { color: var(--act-ink); font-weight: 650; }
	.nearby { list-style: none; padding: 0; display: flex; flex-wrap: wrap; gap: 6px 16px; }
	.nearby li { display: flex; gap: 6px; align-items: center; margin: 0 !important; }
</style>
