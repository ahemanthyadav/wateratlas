<script lang="ts">
	import StatusChip from '$lib/components/StatusChip.svelte';
	import { num } from '$lib/format';
	import { date, DECRETO_5440, sysName, VIGIAGUA } from '$lib/intl/br';

	let { data } = $props();
	const m = $derived(data.municipio);
	const sinceYear = $derived(data.br.window_start.slice(0, 4));
	const all = $derived(m.systems ?? []);
	const saa = $derived(all.filter((s) => s.tipo === 'SAA'));
	const sac = $derived(all.filter((s) => s.tipo === 'SAC'));
	const sacShown = $derived(sac.filter((s) => s.page));
	const sacQuiet = $derived(sac.filter((s) => !s.page));
</script>

<svelte:head>
	<title>{m.name} ({m.uf}) tap water · Brazil · Water Atlas</title>
	<meta name="description" content="Tap water in {m.name}, {m.uf_name}: the {m.n_sys === 1 ? 'water system' : `${m.n_sys} water systems and alternative supplies`} serving the município and their test results from SISAGUA." />
</svelte:head>

<p class="crumbs"><a href="/international">Countries</a> › <a href="/br">Brazil</a> › {m.uf_name}</p>

<p class="eyebrow">Município</p>
<h1>{m.name}</h1>
<p class="sub">
	IBGE code {m.code} · {m.uf_name} · {m.region}{#if m.pop} · {num(m.pop)} residents (IBGE estimate){/if}
	{#if m.pop_served}<br />Registered systems report serving about {num(m.pop_served)} people here{/if}
</p>

<h2>Who supplies the water</h2>
{#if !all.length}
	<p>SISAGUA lists no water system or collective alternative supply for {m.name} for {sinceYear} or later.</p>
{:else}
	<p>
		{#if saa.length === 1}One water system (SAA) serves {m.name}.{:else if saa.length}{num(saa.length)} water systems (SAA) serve parts of {m.name}.{:else}No public water system (SAA) is registered for {m.name}.{/if}
		{#if sac.length} {num(sac.length)} collective alternative {sac.length === 1 ? 'supply' : 'supplies'} (SAC: community wells, condominium or company supplies, water trucks) {sac.length === 1 ? 'is' : 'are'} registered as well.{/if}
		Each has its own report; the operator or your water bill can tell you which one is yours.
	</p>
	{#if m.pop_act}<p class="note">About {num(m.pop_act)} of the people registered here are on a system whose latest test of a health-based parameter failed (“needs attention”).</p>{/if}
{/if}

{#if saa.length}
	<h3>Water systems</h3>
	<ul class="systems">
		{#each saa as s (s.id)}
			<li>
				<a href="/br/system/{s.id}"><b>{sysName(s.name)}</b></a>
				<StatusChip status={s.status} />
				<span class="meta">{#if s.pop}about {num(s.pop)} people here · {/if}{#if s.operator}{sysName(s.operator)} · {/if}{#if s.last}latest test {date(s.last)}{:else}no test since {sinceYear}{/if}</span>
			</li>
		{/each}
	</ul>
{/if}

{#if sacShown.length}
	<details class="section" open={sacShown.length <= 8}>
		<summary>Collective alternative supplies with tests <small>{sacShown.length}</small></summary>
		<div class="inner">
			<ul class="systems">
				{#each sacShown as s (s.id)}
					<li><a href="/br/system/{s.id}"><b>{sysName(s.name)}</b></a> <StatusChip status={s.status} />
						<span class="meta">{#if s.pop}about {num(s.pop)} people · {/if}{#if s.operator}{sysName(s.operator)} · {/if}{#if s.last}latest test {date(s.last)}{/if}</span></li>
				{/each}
			</ul>
		</div>
	</details>
{/if}
{#if sacQuiet.length}
	<details class="section">
		<summary>Alternative supplies with no recent tests <small>{sacQuiet.length}</small></summary>
		<div class="inner">
			<p class="note">These supplies are registered but have no health-based test since {sinceYear} in the published data, so they have no report of their own. That is not the same as clean water.</p>
			<ul class="plain">
				{#each sacQuiet as s (s.id)}
					<li>{sysName(s.name)} <span class="meta">{s.id}{#if s.pop} · about {num(s.pop)} people{/if}</span></li>
				{/each}
			</ul>
		</div>
	</details>
{/if}
<p class="note">Each status is about one system and rests on test results since {sinceYear}: a test result, not a legal violation. <a href="/br">How it is decided</a>.</p>

<h2>Official sources</h2>
<ul>
	<li>Your water bill must carry a monthly summary of the water-quality tests, and the operator must publish a yearly report (<a href={DECRETO_5440} target="_blank" rel="noopener">Decreto nº 5.440/2005</a>).</li>
	<li>The municipal health department (<i lang="pt-BR">Secretaria Municipal de Saúde</i>) of {m.name} runs the water-quality surveillance and receives complaints about the water.</li>
	<li>The <a href={VIGIAGUA} target="_blank" rel="noopener">Ministry of Health’s Vigiagua programme</a> explains the national standard and the surveillance.</li>
</ul>

<style>
	.systems { list-style: none; padding: 0; margin: 10px 0; display: grid; gap: 8px; }
	.systems li { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); padding: 10px 14px; display: flex; flex-wrap: wrap; gap: 6px 10px; align-items: center; }
	.systems .meta { flex-basis: 100%; }
	.plain { font-size: 13.5px; columns: 2; }
</style>
