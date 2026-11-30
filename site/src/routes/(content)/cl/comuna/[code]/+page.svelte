<script lang="ts">
	import StatusChip from '$lib/components/StatusChip.svelte';
	import { num } from '$lib/format';
	import { MINSAL, month, SISS_COMPLAINTS } from '$lib/intl/cl';

	let { data } = $props();
	const c = $derived(data.comuna);
	const m = $derived(data.cl);
	const services = $derived(c.services ?? []);
	const one = $derived(services.length === 1 ? services[0] : null);
</script>

<svelte:head>
	<title>{c.name} tap water · {c.region_name} · Chile · Water Atlas</title>
	<meta name="description" content="Tap water in {c.name}, Chile: the {c.n_services === 1 ? 'urban service area' : `${c.n_services} urban service areas`} placed in the comuna and their monthly results from the water regulator SISS." />
</svelte:head>

<p class="crumbs"><a href="/international">Countries</a> › <a href="/cl">Chile</a> › {c.region_name}</p>

<p class="eyebrow">Comuna</p>
<h1>{c.name}</h1>
<p class="sub">Comuna {c.code}{c.province ? ` · Province of ${c.province}` : ''} · {c.region_name}</p>

<h2>Urban water services here</h2>
{#if one}
	<p>One urban service area of a regulated water company is placed in {c.name}. Its report has the bottom line and every result.</p>
{:else}
	<p>{num(c.n_services)} urban service areas of regulated water companies are placed in {c.name}. Each has its own sources and its own results; your water bill names your company and service.</p>
{/if}

<ul class="services">
	{#each services as sv (sv.id)}
		<li>
			<a href="/cl/service/{sv.id}"><b>{sv.name}</b></a>
			<StatusChip status={sv.status} />
			<span class="meta">{sv.company}{#if (sv.n_comunas ?? 1) > 1} · also serves {(sv.n_comunas ?? 1) - 1} other {(sv.n_comunas ?? 1) - 1 === 1 ? 'comuna' : 'comunas'}{/if}{#if sv.open_names?.length} · latest result not meeting the standard: {sv.open_names.join(', ')}{/if}</span>
		</li>
	{/each}
</ul>
<p class="note">
	Each status is about one service area and rests on SISS’s monthly verdicts from {month(m.window_start)} to {month(m.data_through)}:
	a test result, not a legal violation. <a href="/cl">How it is decided</a>.
	Services are placed by their names, as SISS publishes no boundaries, so a service listed here may cover only part of {c.name}.
	Rural systems (APR) are not covered: parts of the comuna outside the towns may get their water from one.
</p>

<h2>Official sources</h2>
<ul>
	<li>Questions or complaints about the water: first the company, then <a href={SISS_COMPLAINTS} target="_blank" rel="noopener">SISS</a>.</li>
	<li>Health advice: the <a href={MINSAL} target="_blank" rel="noopener">Ministry of Health</a> and the SEREMI de Salud of {c.region_name}.</li>
</ul>

<style>
	.services { list-style: none; padding: 0; margin: 10px 0; display: grid; gap: 8px; }
	.services li { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); padding: 10px 14px; display: flex; flex-wrap: wrap; gap: 6px 10px; align-items: center; }
	.services .meta { flex-basis: 100%; }
</style>
