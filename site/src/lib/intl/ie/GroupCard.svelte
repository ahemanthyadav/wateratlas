<script lang="ts">
	import StatusIcon from '$lib/components/StatusIcon.svelte';
	import { plural } from '$lib/format';
	import { amount, GROUPS, groupState, monthYearIe, RAL_GROUP, RAL_REASONS, type Group, type IeMeta, type IeZone } from '$lib/intl/ie';

	let { zone: z, group: g, meta: m }: { zone: IeZone; group: Group; meta: IeMeta } = $props();
	const ps = $derived((z.params ?? []).filter((p) => p.group === g));
	const state = $derived(groupState(z, g));
	const ral = $derived((z.ral?.reasons ?? []).filter((r) => RAL_GROUP[r] === g));
	const failed = $derived(ps.filter((p) => p.n_over));
	const since = $derived(m.window_start?.slice(0, 4));

	const line = $derived.by(() => {
		if (!m.results_loaded) return ral.length ? '' : 'Test results are not in this build.';
		if (!ps.length) return `No result in the EPA data since ${since}. Not tested is not the same as below the limit.`;
		if (!failed.length) return `Tested on ${ps.reduce((a, p) => Math.max(a, p.n), 0)} ${plural(ps.reduce((a, p) => Math.max(a, p.n), 0), 'date')} since ${since}; every result met the limit.`;
		return '';
	});
</script>

<article class="card {state}">
	<header>
		<StatusIcon tone={state} size={22} />
		<h3>{GROUPS[g].label}</h3>
	</header>
	<p class="small">{GROUPS[g].covers}</p>
	{#each ral as r (r)}<p class="line"><b>Remedial Action List:</b> {RAL_REASONS[r]}.</p>{/each}
	{#each failed as p (p.parameter)}
		<p class="line">
			<b>{p.parameter}</b> failed {p.n_over} of {p.n} sampling {plural(p.n, 'date')}, latest {monthYearIe(p.last_over)}.
			{#if p.worst != null}Highest: {amount(p.worst, p.unit)} ({monthYearIe(p.worst_date)}){#if p.limit != null}; limit {amount(p.limit, p.unit)}{/if}.{/if}
			{#if p.resolved}A later test passed ({monthYearIe(p.last_pass)}).{:else if p.state === 'act'}No later passing test in this build.{/if}
		</p>
	{/each}
	{#if line}<p class="line">{line}</p>{/if}
	{#if g === 'lead' && failed.length}<p class="small">One failed tap sample can reflect one building’s pipes rather than the supply.</p>{/if}
</article>

<style>
	.card { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); padding: 14px 15px; border-top: 3px solid var(--unknown); display: flex; flex-direction: column; }
	.card.ok { border-top-color: var(--ok); } .card.watch { border-top-color: var(--watch); } .card.act { border-top-color: var(--act); }
	header { display: flex; align-items: center; gap: 8px; }
	h3 { margin: 0; font-size: 15.5px; }
	.line { margin: 8px 0 0; font-size: 14px; }
	.small { font-size: 12px; color: var(--muted); margin: 4px 0 0; }
</style>
