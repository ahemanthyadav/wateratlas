<script lang="ts">
	import { monthYear, num, title } from '$lib/format';
	import { OWNER, SOURCE, SOURCE_SHORT, TYPE } from '$lib/labels';
	import type { CountySystem } from '$lib/types';
	import { ui } from '$lib/ui.svelte';
	import Badges from './Badges.svelte';
	import ViolationList from './ViolationList.svelte';

	let { system: s, since, here = false }: { system: CountySystem; since: string; here?: boolean } = $props();
	let open = $state(false);

	// Opening a card emphasises that utility's service area on the map.
	function toggled(e: Event) {
		open = (e.currentTarget as HTMLDetailsElement).open;
		ui.emphasis = open ? [...new Set([...ui.emphasis, s.pwsid])] : ui.emphasis.filter((p) => p !== s.pwsid);
	}
	const paperwork = $derived((s.viol5_n ?? 0) - (s.hb5_n ?? 0));
	const cws = $derived(s.type === 'CWS');
</script>

<details class="sys {s.status ?? 'ok'}" class:hl={here} {open} ontoggle={toggled}>
	<summary>
		<div class="top">
			<div class="nm">{title(s.name)}</div>
			{#if here}<span class="badge here">Covers your location</span>{/if}
		</div>
		<div class="meta">
			{num(s.pop_here ?? s.pop)} people{(s.n_counties ?? 1) > 1 ? ' here (est.)' : ''} · {SOURCE_SHORT[s.src ?? ''] ?? 'Source not reported'}
		</div>
		<Badges system={s} />
	</summary>
	<div class="body">
		<p><b>Source:</b> {SOURCE[s.src ?? ''] ?? 'Not reported'}{#if s.buys_from?.length} — buys from {s.buys_from.map(title).join(', ')}{/if}</p>
		<p>
			<b>Run by:</b> {OWNER[s.owner ?? ''] ?? 'Not reported'}{#if !cws} · {TYPE[s.type] ?? s.type}{/if}{#if s.conns} · {num(s.conns)} connections{/if}{#if (s.n_counties ?? 1) > 1} · serves {s.n_counties} counties ({num(s.pop)} people in all){/if}
		</p>
		{#if s.viols?.length}
			<h4>Health-based violations</h4>
			<ViolationList viols={s.viols} />
		{:else}
			<p><b>Health-based violations since {since}:</b> none on record.</p>
		{/if}
		{#if paperwork > 0}<p class="meta">Also {num(paperwork)} monitoring, reporting or paperwork violations since {since}.</p>{/if}
		{#if s.pb90_ppb != null}
			<p><b><a href="/contaminants/lead">Lead</a>:</b> {s.pb90_ppb} ppb at the 90th-percentile home ({monthYear(s.pb90_date)}); action level 15 ppb.</p>
		{/if}
		{#if s.pfas?.length}
			<p><b><a href="/contaminants/pfas">PFAS</a> found:</b> {s.pfas.slice(0, 4).map((p) => `${p.c} up to ${p.max_ppt} ppt${p.over ? ' (over limit)' : ''}`).join('; ')}.</p>
		{:else if s.pfas_tested}
			<p><b>PFAS:</b> tested, none detected.</p>
		{:else if cws}
			<p><b>PFAS:</b> not part of the national testing round.</p>
		{/if}
		{#if cws}
			<a class="cta" href="/utility/{s.pwsid}">See the full water report →</a>
		{:else}
			<p class="meta">{#if s.phone}Phone {s.phone} · {/if}ID {s.pwsid} ·
				<a target="_blank" rel="noopener" href="https://echo.epa.gov/detailed-facility-report?fid={s.pwsid}&sys=SDWIS">EPA record</a></p>
		{/if}
	</div>
</details>

<style>
	.sys { background: var(--surface); border: 1px solid var(--line); border-left: 4px solid var(--ok); border-radius: var(--radius); margin: 8px 0; }
	.sys.watch { border-left-color: var(--watch); } .sys.act { border-left-color: var(--act); }
	.sys.hl { box-shadow: 0 0 0 2px var(--accent); }
	summary { list-style: none; cursor: pointer; padding: 12px 14px; }
	summary::-webkit-details-marker { display: none; }
	summary:hover .nm { color: var(--accent); }
	.top { display: flex; justify-content: space-between; gap: 8px; align-items: flex-start; }
	.nm { font-weight: 650; overflow-wrap: anywhere; }
	.here { background: var(--accent); color: #fff; }
	.meta { font-size: 13px; color: var(--muted); }
	.body { padding: 4px 14px 14px; border-top: 1px solid var(--line); font-size: 14px; }
	.body h4 { margin: 12px 0 4px; font-size: 13px; }
	.body p { margin: 8px 0; }
	.cta { display: inline-block; margin-top: 6px; font-weight: 650; text-decoration: none; }
	.cta:hover { text-decoration: underline; }
</style>
