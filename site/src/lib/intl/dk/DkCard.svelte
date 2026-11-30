<script lang="ts">
	import StatusIcon from '$lib/components/StatusIcon.svelte';
	import { monthYear } from '$lib/format';
	import { CARD_TITLE, CLASS_TEXT, GSTATUS_TEXT, valueText, type DkCard, type DkRow } from '$lib/intl/dk';

	let { card, pfasSumThrough }: { card: DkCard; pfasSumThrough?: string } = $props();
	const t = $derived(CARD_TITLE[card.key] ?? { en: card.key, da: '' });
	const rows = $derived(card.rows ?? []);
	const level = $derived(card.level ?? 'unknown');
	const ORDER = { act: 0, watch: 1, ok: 2, unknown: 3 } as const;
	const worst = $derived(
		[...rows].filter((r) => r.level).sort((a, b) => ORDER[a.level!] - ORDER[b.level!])[0] as DkRow | undefined
	);
	const latest = $derived(rows.map((r) => r.date ?? '').sort().at(-1));

	const line = $derived.by(() => {
		if (!rows.length) return 'No result on record in the last 25 years.';
		const w = worst;
		if (!w) return card.key === 'pfas'
			? `PFAS measured (latest ${monthYear(latest)}), but there is no sum result to compare with the legal limits.`
			: 'Shown for information; no legal limit applies.';
		const at = `${valueText(w)}${w.date ? `, ${monthYear(w.date)}` : ''}`;
		switch (w.why) {
			case 'over': return `Latest sample over the limit: ${w.en} ${at}. A test result, not a legal violation.`;
			case 'over_old': return `The last test, ${at}, was over the limit; nothing newer is on record.`;
			case 'over_before': return `Over the limit in ${monthYear(w.peak_date)}; the latest sample (${at}) was below it.`;
			case 'over_national': return `${w.en} over a limit Denmark sets as a precaution: ${at}.`;
			case 'over_indicator': return `Over the indicator limit: ${at}. An indicator signals a water-quality or treatment problem; it is not a health limit.`;
		}
		if (level === 'unknown') return `Not tested in the last five years. Last result ${monthYear(latest)}.`;
		const found = rows.some((r) => r.level === 'ok' && (r.gstatus === 'found' || r.gstatus === 'over_before'));
		return found ? 'Found in the latest sample, below the limit.' : 'Not found in the latest sample.';
	});
</script>

<article class="card {level}">
	<header>
		<StatusIcon tone={level} size={22} />
		<h3>{t.en}{#if t.da && t.da !== t.en} <span class="da" lang="da">{t.da}</span>{/if}</h3>
	</header>
	<p class="line">{line}</p>
	{#if rows.length}
		<table>
			<tbody>
				{#each rows as r (r.src + r.key)}
					<tr class:dim={!r.level || r.level === 'unknown'}>
						<td>
							{r.en}
							<span class="small">{r.lim_text ? `limit ${r.lim_text}` : CLASS_TEXT[r.eff_cls]}{r.eff_cls === 'national' ? ' (precautionary)' : ''}</span>
						</td>
						<td class="n">
							{#if r.series_url}<a href={r.series_url} target="_blank" rel="noopener" title="GEUS time series">{valueText(r)}</a>{:else}{valueText(r)}{/if}
							<span class="small">{monthYear(r.date)}</span>
						</td>
					</tr>
					{#if r.gstatus === 'over' || r.gstatus === 'over_before'}
						<tr><td colspan="2" class="small gs">GEUS: {GSTATUS_TEXT[r.gstatus]}</td></tr>
					{/if}
				{/each}
			</tbody>
		</table>
	{/if}
	{#if card.key === 'pfas' && pfasSumThrough}
		<p class="small foot">GEUS’s PFAS sum results in this data run to {monthYear(pfasSumThrough)}; newer PFAS samples appear only as single substances.</p>
	{/if}
</article>

<style>
	.card { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); padding: 14px 15px; border-top: 3px solid var(--unknown); display: flex; flex-direction: column; }
	.card.ok { border-top-color: var(--ok); } .card.watch { border-top-color: var(--watch); } .card.act { border-top-color: var(--act); }
	header { display: flex; align-items: center; gap: 8px; }
	h3 { margin: 0; font-size: 15.5px; }
	.da { font-weight: 400; color: var(--muted); font-size: 13px; }
	.line { margin: 8px 0 6px; font-size: 14px; }
	table { width: 100%; border-collapse: collapse; font-size: 13px; margin-top: auto; }
	td { padding: 4px 0; vertical-align: top; border-top: 1px solid var(--line); }
	td.n { text-align: right; white-space: nowrap; padding-left: 8px; }
	.small { display: block; font-size: 11.5px; color: var(--muted); }
	.gs { border-top: none; padding-top: 0; }
	tr.dim td { color: var(--muted); }
	.foot { margin: 8px 0 0; }
</style>
