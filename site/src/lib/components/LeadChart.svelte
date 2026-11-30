<script lang="ts">
	// 90th-percentile lead results over time against the 15 ppb action level.
	let { rows }: { rows: { d: string; ppb: number }[] } = $props();
	const W = 560, H = 130, L = 26, B = 18;
	const t = (d: string) => new Date(d + 'T00:00:00').getTime();
	const t0 = $derived(t(rows[0].d));
	const t1 = $derived(Math.max(t(rows[rows.length - 1].d), t0 + 1));
	const top = $derived(Math.max(20, ...rows.map((r) => r.ppb)) * 1.1);
	const x = (d: string) => L + ((t(d) - t0) / (t1 - t0)) * (W - L - 6);
	const y = (v: number) => H - B - (v / top) * (H - B - 8);
	const path = $derived(rows.map((r, i) => `${i ? 'L' : 'M'}${x(r.d).toFixed(1)},${y(r.ppb).toFixed(1)}`).join(' '));
	const peak = $derived(rows.reduce((a, b) => (b.ppb > a.ppb ? b : a)));
</script>

<figure>
	<svg viewBox="0 0 {W} {H}" role="img"
		aria-label="Lead results from {rows[0].d.slice(0, 4)} to {rows[rows.length - 1].d.slice(0, 4)}. Highest: {peak.ppb} parts per billion in {peak.d.slice(0, 4)}. Latest: {rows[rows.length - 1].ppb}.">
		<line class="al" x1={L} x2={W} y1={y(15)} y2={y(15)} />
		<text x={W - 2} y={y(15) - 3} text-anchor="end" class="alt">action level 15 ppb</text>
		<line class="axis" x1={L} x2={W} y1={H - B} y2={H - B} />
		<text x={L - 4} y={y(0) + 3} text-anchor="end">0</text>
		<text x={L - 4} y={y(top / 1.1) + 3} text-anchor="end">{Math.round(top / 1.1)}</text>
		<path d={path} />
		{#each rows as r (r.d)}
			<circle cx={x(r.d)} cy={y(r.ppb)} r="2.6" class:over={r.ppb > 15}><title>{r.d}: {r.ppb} ppb</title></circle>
		{/each}
		<text x={L} y={H - 4}>{rows[0].d.slice(0, 4)}</text>
		<text x={W - 2} y={H - 4} text-anchor="end">{rows[rows.length - 1].d.slice(0, 4)}</text>
	</svg>
</figure>

<style>
	figure { margin: 8px 0; }
	svg { width: 100%; height: auto; display: block; }
	path { fill: none; stroke: #0b5c7a; stroke-width: 1.4; }
	circle { fill: #0b5c7a; }
	circle.over { fill: #b3341f; }
	.al { stroke: #b3341f; stroke-dasharray: 4 3; stroke-width: 1; }
	.alt { fill: #b3341f; }
	.axis { stroke: var(--line); }
	text { font-size: 10px; fill: var(--muted); }
</style>
