<script lang="ts">
	import StatusIcon from '$lib/components/StatusIcon.svelte';
	import { monthYear } from '$lib/format';
	import { CARD_TITLE, limitText, valueText, type KrCard, type KrRow } from '$lib/intl/kr';

	let { card }: { card: KrCard } = $props();
	const t = $derived(CARD_TITLE[card.key] ?? { en: card.key, ko: '' });
	const rows = $derived(card.rows ?? []);
	const level = $derived(card.level);
	const ORDER = { act: 0, watch: 1, ok: 2 } as const;
	const ratio = (r: KrRow): number => (r.max != null && r.lim ? r.max / r.lim : 0);
	const worst = $derived([...rows].sort((a, b) => ORDER[a.level] - ORDER[b.level] || ratio(b) - ratio(a))[0] as KrRow | undefined);
	const numeric = (r: KrRow): boolean => r.kind === 'max' || r.kind === 'max_groundwater' || r.kind === 'range';

	const line = $derived.by(() => {
		if (!rows.length) {
			return card.key === 'uranium'
				? 'Not tested at this plant in the period. Korea’s uranium limit applies only to tap water made from groundwater.'
				: 'Not tested at this plant in the period.';
		}
		const w = worst!;
		if (!level) return `Measured (highest ${valueText({ ...w, value: w.max })}, ${monthYear(w.max_date)}), but the legal limit applies only to plants that use groundwater.`;
		if (w.level === 'act') return `Latest test over the limit: ${w.en} ${valueText(w)}, ${monthYear(w.date)}. A test result, not a legal violation.`;
		if (w.level === 'watch') {
			const at = `${valueText({ ...w, value: w.over_value, text: w.over_text })} in ${monthYear(w.over_date)}`;
			return w.cls === 'health'
				? `${w.en} was over the limit (${at}); later tests met it.`
				: `${w.en} was over the indicator limit (${at}). An indicator signals a taste, appearance or treatment problem; it is not a health limit.`;
		}
		if (rows.every((r) => numeric(r) && !r.n_found && r.key !== 'ph')) return `Reported as 0 in every test (${w.n} ${w.n === 1 ? 'test' : 'tests'}).`;
		if (!numeric(w) || !w.max) return `Every test met the standard (${w.n} ${w.n === 1 ? 'test' : 'tests'}).`;
		return rows.length === 1
			? `Every test met the limit. Highest: ${valueText({ ...w, value: w.max })} (${monthYear(w.max_date)}).`
			: `Every test met its limit. Closest to a limit: ${w.en}, highest ${valueText({ ...w, value: w.max })} (${monthYear(w.max_date)}).`;
	});
</script>

<article class="card {level ?? 'info'}">
	<header>
		{#if level}<StatusIcon tone={level} size={22} />{/if}
		<h3>{t.en} <span class="ko" lang="ko">{t.ko}</span></h3>
	</header>
	<p class="line">{line}</p>
	{#if rows.length}
		<table>
			<tbody>
				{#each rows as r (r.key)}
					<tr class:flag={r.level !== 'ok'}>
						<td>
							{#if r.level !== 'ok'}<StatusIcon tone={r.level} size={13} /> {/if}{r.en} <span class="ko" lang="ko">{r.ko}</span>
							<span class="small">{r.applies ? limitText(r) : `${limitText(r)} (groundwater-fed plants only)`}</span>
						</td>
						<td class="n">
							{valueText(r)}
							<span class="small">{monthYear(r.date)}{#if numeric(r) && r.max != null && r.max !== r.value}; high {valueText({ ...r, value: r.max })}{/if}</span>
						</td>
					</tr>
				{/each}
			</tbody>
		</table>
	{/if}
</article>

<style>
	.card { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); padding: 14px 15px; border-top: 3px solid var(--unknown); display: flex; flex-direction: column; }
	.card.ok { border-top-color: var(--ok); } .card.watch { border-top-color: var(--watch); } .card.act { border-top-color: var(--act); }
	.card.info { border-top-color: var(--line); }
	header { display: flex; align-items: center; gap: 8px; }
	h3 { margin: 0; font-size: 15.5px; }
	.ko { font-weight: 400; color: var(--muted); font-size: 12.5px; }
	.line { margin: 8px 0 6px; font-size: 14px; }
	table { width: 100%; border-collapse: collapse; font-size: 13px; margin-top: auto; }
	td { padding: 4px 0; vertical-align: top; border-top: 1px solid var(--line); }
	td.n { text-align: right; white-space: nowrap; padding-left: 8px; }
	.small { display: block; font-size: 11.5px; color: var(--muted); }
	tr.flag td { font-weight: 600; }
</style>
