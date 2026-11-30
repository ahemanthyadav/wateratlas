<script lang="ts">
	import StatusBanner from '$lib/components/StatusBanner.svelte';
	import { dataUrl } from '$lib/data';
	import { num } from '$lib/format';
	import {
		clVerdict, GROUP_ORDER, limit, MINSAL, month, result, SISS_COMPLAINTS, SISS_QUALITY, typeLabel, type ClParam
	} from '$lib/intl/cl';
	import ClCard from '$lib/intl/cl/ClCard.svelte';

	let { data } = $props();
	const s = $derived(data.service);
	const m = $derived(data.cl);
	const since = $derived(month(m.window_start));
	const v = $derived(clVerdict(s, m));
	const comunas = $derived(s.comunas ?? []);
	const main = $derived(comunas[0]);
	const cards = $derived(new Map((s.cards ?? []).map((c) => [c.grp, c])));
	// Most serious first, untested last; within a level keep the fixed group order.
	const RANK = { act: 0, watch: 1, ok: 2, unknown: 3 } as const;
	const groups = $derived(
		[...GROUP_ORDER].sort((a, b) => RANK[cards.get(a)?.status ?? 'unknown'] - RANK[cards.get(b)?.status ?? 'unknown'])
	);
	const failures = $derived(s.failures ?? []);
	const byType = $derived.by(() => {
		const out = new Map<ClParam['type'], ClParam[]>();
		for (const p of s.params ?? []) out.set(p.type, [...(out.get(p.type) ?? []), p]);
		return [...out.entries()];
	});
	const where = $derived(
		comunas.length ? comunas.slice(0, 3).map((c) => c.name).join(', ') + (comunas.length > 3 ? ` and ${comunas.length - 3} more` : '') : ''
	);
	const VERDICT = { pass: 'met', fail: 'not met', not_reported: 'not reported', no_service: 'no service', pending: 'under review' } as const;
</script>

<svelte:head>
	<title>{s.name}{main && main.name !== s.name ? ` (${main.name})` : ''} tap water · {s.company_short} · Chile · Water Atlas</title>
	<meta name="description" content="{s.name}, {s.company_short}{where ? `, ${where}` : ''}: {v.title.toLowerCase()}. Monthly results from the water regulator SISS for arsenic, lead, nitrate, bacteria and more." />
</svelte:head>

<p class="crumbs">
	<a href="/international">Countries</a> › <a href="/cl">Chile</a>
	{#if s.region_name}{' › '}{s.region_name}{/if}
	{#if main && comunas.length === 1}{' › '}<a href="/cl/comuna/{main.code}">{main.name}</a>{/if}
</p>

<p class="eyebrow">Service area report</p>
<h1>{s.name}</h1>
<p class="sub">
	Service area (<span lang="es">servicio</span> “{s.name_siss}”) of {s.company}{s.region_name ? ` · ${s.region_name}` : ''}
</p>
{#if comunas.length}
	<p class="serves">
		In {comunas.length === 1 ? 'the comuna of' : 'the comunas of'}
		{#each comunas as c, i (c.code)}{i ? (i === comunas.length - 1 ? ' and ' : ', ') : ' '}<a href="/cl/comuna/{c.code}">{c.name}</a>{/each}.
		<span class="meta">{s.loc_note ?? 'Placed by its name; SISS publishes no boundaries.'}</span>
	</p>
{:else}
	<p class="serves meta">We could not place this service in a comuna from its name with confidence, so it is not on the map. The company can say which streets it covers.</p>
{/if}

<StatusBanner verdict={v} />
<p class="note">A test result, not a legal violation. Data through {month(m.data_through)}; results published for {s.months_tested ?? 0} of the last 12 months{s.last_test ? `, the latest for ${month(s.last_test)}` : ''}.</p>

<h2 id="quality">What’s in the water</h2>
<p class="note">Each card shows the latest monthly result SISS published for one group of parameters and the NCh409/1 limit it was judged against. Results are monthly averages of the company’s own samples; many parameters are tested only once or twice a year. “Not tested” is not the same as “below the limit”.</p>
<div class="grid">
	{#each groups as g (g)}<ClCard grp={g} card={cards.get(g)} {since} />{/each}
</div>

<section class="actions">
	<h2 id="actions">What you can do</h2>
	<ul>
		<li><b>Ask the company.</b> {s.company} runs this service and can explain a result and what it is doing about it; its contact details are on your water bill.</li>
		<li><b>Complain to the regulator.</b> If the company does not answer, or the water looks, smells or tastes wrong, you can <a href={SISS_COMPLAINTS} target="_blank" rel="noopener">file a complaint with SISS</a> (phone 800 381 800).</li>
		<li><b>Check health advice.</b> The <a href={MINSAL} target="_blank" rel="noopener">Ministry of Health</a> and your regional health authority (SEREMI de Salud{s.region_name ? ` ${s.region_name}` : ''}) are the health authority for drinking water.</li>
		<li><b>Read the original files.</b> SISS’s <a href={SISS_QUALITY} target="_blank" rel="noopener">water-quality page</a> has every monthly file (“Detalle por servicios”); look for “{s.company}” and “{s.name_siss}”.</li>
	</ul>
</section>

<h2>More about this service area</h2>

<details class="section" open={failures.length > 0}>
	<summary>Results that did not meet the standard <small>{failures.length ? `${failures.length} since ${month(m.history_start)}` : `none since ${month(m.history_start)}`}</small></summary>
	<div class="inner">
		{#if failures.length}
			<table>
				<thead><tr><th>Month</th><th>Parameter</th><th class="n">Monthly average</th><th>Limit</th><th></th></tr></thead>
				<tbody>
					{#each failures as f, i (i)}
						<tr><td>{month(f.month)}</td><td>{f.name}{f.health ? '' : ' (indicator)'}</td><td class="n">{result(f.value, f.text, f.unit)}</td><td>{limit(f.lim, f.unit)}</td>
							<td class="meta">{f.note === 1 ? 'average met the limit; samples did not' : ''}</td></tr>
					{/each}
				</tbody>
			</table>
			<p class="note">SISS marks a month “No Cumple” when the average is over the limit, or when individual samples exceeded what NCh409/1 tolerates even though the average met it.</p>
		{:else}
			<p>Every result SISS evaluated since {month(m.history_start)} met the standard.</p>
		{/if}
	</div>
</details>

<details class="section">
	<summary>All 43 parameters <small>latest result since {since}</small></summary>
	<div class="inner">
		{#each byType as [type, ps] (type)}
			<h3>{typeLabel(type)}</h3>
			<div class="scroll">
				<table>
					<thead><tr><th>Parameter</th><th class="n">Latest</th><th>Month</th><th>Limit</th><th>Verdict</th><th class="n">Results</th></tr></thead>
					<tbody>
						{#each ps as p (p.code)}
							<tr>
								<td>{p.name} <span class="meta" lang="es">{p.code.toLowerCase()}</span></td>
								<td class="n">{p.month ? result(p.value, p.text, p.unit) : '–'}</td>
								<td>{p.month ? month(p.month) : 'not tested'}</td>
								<td>{limit(p.lim, p.unit, p.code)}</td>
								<td>{p.verdict ? VERDICT[p.verdict] : ''}</td>
								<td class="n">{num(p.n_tests ?? 0)}{#if p.n_fail} <span class="meta">({p.n_fail} not met)</span>{/if}{#if p.n_not_reported} <span class="meta">({p.n_not_reported} not reported)</span>{/if}</td>
							</tr>
						{/each}
					</tbody>
				</table>
			</div>
		{/each}
		<p class="note">“Results” counts the months since {since} in which SISS published a value. In the other months the parameter was not due (NCh409/1 sets monthly, twice-yearly or yearly control depending on the parameter and the source), not reported, or under review.</p>
	</div>
</details>

<details class="section">
	<summary>About this record</summary>
	<div class="inner">
		<dl class="facts">
			<dt>SISS service name</dt><dd lang="es">{s.name_siss}</dd>
			<dt>Company</dt><dd>{s.company}</dd>
			{#if s.region_name}<dt>Region</dt><dd>{s.region_name}</dd>{/if}
			<dt>In the files since</dt><dd>{month(s.first_month)} (the earliest file loaded is {month(m.history_start)})</dd>
			<dt>Location</dt><dd>{s.loc_method === 'manual' ? 'checked by hand' : s.loc_method === 'comuna' ? 'service name matches the comuna’s name' : s.loc_method === 'place' ? 'service name matches a town in GeoNames, located in a comuna' : 'not placed'}</dd>
		</dl>
	</div>
</details>

<p class="note" style="margin-top:22px">
	Source: Superintendencia de Servicios Sanitarios (SISS), Detalle por servicios (Creative Commons Attribution).
	<a href={dataUrl(`intl/cl/service/${s.id}.json`)}>This record as JSON</a> ·
	<a href="/cl">How the bottom line is decided</a> ·
	<a href="/corrections">Report an error</a>
</p>

<style>
	.grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(215px, 1fr)); gap: 10px; margin: 10px 0 4px; }
	.serves { font-size: 14px; }
	.actions ul { list-style: none; padding: 0; margin: 0; display: grid; gap: 8px; }
	.actions li { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); padding: 12px 14px; font-size: 14.5px; }
	table { font-size: 13.5px; }
	h3 { font-size: 14.5px; margin: 14px 0 4px; }
	.scroll { overflow-x: auto; }
</style>
