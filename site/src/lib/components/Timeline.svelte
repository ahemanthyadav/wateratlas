<script lang="ts">
	// Violations per year as stacked bars, with the same numbers in a table for
	// screen readers and anyone who prefers them.
	let { rows, from, to }: { rows: { y: number; hb: number; other: number }[]; from: number; to: number } = $props();

	const years = $derived.by(() => {
		const by = new Map(rows.map((r) => [r.y, r]));
		const out = [];
		for (let y = from; y <= to; y++) out.push(by.get(y) ?? { y, hb: 0, other: 0 });
		return out;
	});
	const max = $derived(Math.max(1, ...years.map((r) => r.hb + r.other)));
	const W = 560, H = 120, PAD = 18;
	const bw = $derived((W - 4) / years.length);
	const h = (n: number) => (n / max) * (H - PAD - 6);
	let showTable = $state(false);
</script>

<figure>
	<svg viewBox="0 0 {W} {H}" role="img" aria-label="Violations per year, {from} to {to}. Highest year: {max}.">
		{#each years as r, i (r.y)}
			{@const x = 2 + i * bw}
			<rect x={x + 0.5} y={H - PAD - h(r.hb + r.other)} width={Math.max(1, bw - 1.5)} height={h(r.other)} class="other"><title>{r.y}: {r.other} monitoring or reporting</title></rect>
			<rect x={x + 0.5} y={H - PAD - h(r.hb)} width={Math.max(1, bw - 1.5)} height={h(r.hb)} class="hb"><title>{r.y}: {r.hb} health-based</title></rect>
			{#if r.y % 5 === 0}<text x={x + bw / 2} y={H - 4} text-anchor="middle">{r.y}</text>{/if}
		{/each}
		<line x1="0" x2={W} y1={H - PAD} y2={H - PAD} />
		<text x="2" y="10">{max}</text>
	</svg>
	<figcaption>
		<span><i class="hb"></i> Health-based</span>
		<span><i class="other"></i> Monitoring, reporting, paperwork</span>
		<button class="linkish" onclick={() => (showTable = !showTable)}>{showTable ? 'Hide' : 'Show'} as table</button>
	</figcaption>
</figure>
{#if showTable}
		<table>
			<thead><tr><th>Year</th><th>Health-based</th><th>Other</th></tr></thead>
			<tbody>
				{#each years.filter((r) => r.hb + r.other > 0) as r (r.y)}<tr><td>{r.y}</td><td>{r.hb}</td><td>{r.other}</td></tr>{/each}
			</tbody>
		</table>
{/if}

<style>
	figure { margin: 8px 0; }
	svg { width: 100%; height: auto; display: block; }
	.hb { fill: #b3341f; background: #b3341f; }
	.other { fill: #c9c4b4; background: #c9c4b4; }
	line { stroke: var(--line); }
	text { font-size: 10px; fill: var(--muted); }
	figcaption { display: flex; flex-wrap: wrap; gap: 4px 14px; font-size: 12.5px; color: var(--muted); margin-top: 4px; align-items: center; }
	i { display: inline-block; width: 10px; height: 10px; border-radius: 2px; vertical-align: -1px; }
	table { margin-top: 8px; font-size: 13px; }
</style>
