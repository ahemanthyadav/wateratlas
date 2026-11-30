<script lang="ts">
	import StatusBanner from '$lib/components/StatusBanner.svelte';
	import StatusIcon from '$lib/components/StatusIcon.svelte';
	import { dataUrl } from '$lib/data';
	import { longDate, num } from '$lib/format';
	import {
		chemList, flagText, LINKS, nzCards, nzVerdict, pathwayText, people, rule, RULE_ORDER, RULE_TONE, RULE_WORDS, RULES
	} from '$lib/intl/nz';
	import NzCard from '$lib/intl/nz/NzCard.svelte';

	let { data } = $props();
	const s = $derived(data.supply);
	const year = $derived(data.nz.year);
	const v = $derived(nzVerdict(s, year));
	const RANK = { act: 0, watch: 1, ok: 2, unknown: 3 } as const;
	const cards = $derived(nzCards(s, year).sort((a, b) => RANK[a.tone] - RANK[b.tone]));
	const rules = $derived(RULE_ORDER.map((k) => ({ k, v: rule(s, k) })).filter((r) => r.v));
	const DWSP = { lodged: 'Lodged', lodged_voluntary: 'Lodged (not required)', missing: 'Required, not lodged', not_required: 'Not required' };
</script>

<svelte:head>
	<title>{s.name} drinking water ({s.id}) · New Zealand · Water Atlas</title>
	<meta name="description" content="{s.name}, a {s.supply_type?.toLowerCase() ?? 'drinking-water supply'} run by {s.supplier} in {s.region_name}: {v.title.toLowerCase()}. Notices, E. coli and chemical notifications and rules compliance for {year}." />
</svelte:head>

<p class="crumbs">
	<a href="/international">Countries</a> › <a href="/nz">New Zealand</a> › <a href="/nz/region/{s.region_slug}">{s.region_name}</a>
</p>

<p class="eyebrow">Drinking-water supply report</p>
<h1>{s.name}</h1>
<p class="sub">
	Supply {s.id} · {s.supply_type ?? 'Registered supply'} · {s.region_name}<br />
	Run by {s.supplier}{s.category && s.category !== 'Council' && s.category !== s.supplier ? ` (${s.private ? 'private or community supplier' : s.category})` : ''} · {people(s.pop)}
</p>

<StatusBanner verdict={v} />
<p class="note">Compliance records for the calendar year {year}, published by the regulator on {longDate(data.nz.published)}. Not a test result and not today’s situation. <a href="/nz#bottom-line">How the bottom line is decided</a>.</p>

<h2 id="quality">What’s in the water</h2>
<p class="note">
	The regulator does not publish measured values per supply. Each card counts the records for one group in {year}:
	notifications from accredited laboratories when a result was over the limit, and the treatment barriers on the
	register. No notification is not the same as “tested and below the limit”.
</p>
<div class="grid">
	{#each cards as c (c.key)}<NzCard card={c} />{/each}
</div>

<section class="actions">
	<h2 id="actions">What you can do</h2>
	<ul>
		<li><b>Check for a notice in force today.</b> {s.supplier} must tell consumers about boil-water, do-not-drink and do-not-use notices; check its website or local news. The regulator explains <a href={LINKS.notices} target="_blank" rel="noopener">what each kind of notice means</a> and <a href={LINKS.boil} target="_blank" rel="noopener">how to stay safe during a boil-water notice</a>.</li>
		<li><b>Look the supply up on the public register.</b> The regulator’s <a href={LINKS.register} target="_blank" rel="noopener">register of drinking-water supplies (Hinekōrako)</a> lists every registered supply; search for {s.id}.</li>
		<li><b>Ask the supplier.</b> {s.supplier} runs this supply and can explain a notice, a finding or a gap in its reports, and what it is doing about it.</li>
		<li><b>Raise a concern.</b> If you think your drinking water is unsafe, the regulator says <a href={LINKS.concerned} target="_blank" rel="noopener">what to do and whom to contact</a>.</li>
	</ul>
</section>

<h2>More about this supply</h2>

{#if s.in_rules}
	<details class="section" open={rules.some((r) => r.v !== 'met')}>
		<summary>Performance against the rules, {year} <small>{rules.filter((r) => r.v === 'met').length} of {rules.length} categories all met</small></summary>
		<div class="inner">
			<p class="note">Self-reported by the supplier against the Drinking Water Quality Assurance Rules. “Almost met” is 95–99% of reported requirements, “partially met” 1–94%. Categories that do not apply to this supply are left out.</p>
			<table>
				<thead><tr><th>Rule category</th><th>Result</th></tr></thead>
				<tbody>
					{#each rules as r (r.k)}
						<tr><td>{RULES[r.k].label}{#if RULES[r.k].germ} <span class="meta">(germ treatment)</span>{/if}</td>
							<td><span class="verdict"><StatusIcon tone={RULE_TONE[r.v!]} size={14} /> {RULE_WORDS[r.v!]}</span></td></tr>
					{/each}
				</tbody>
			</table>
		</div>
	</details>
{:else}
	<details class="section">
		<summary>Performance against the rules <small>not published for this supply</small></summary>
		<div class="inner"><p>The regulator publishes rules performance for council and government supplies only. {s.private ? 'This is a private or community supply.' : ''}</p></div>
	</details>
{/if}

<details class="section">
	<summary>Notifications to the regulator, {year} <small>{(s.n_lab_ecoli ?? 0) + (s.n_lab_chem ?? 0) + (s.n_sup_unsafe ?? 0) + (s.n_sup_mav ?? 0) || 'none'}</small></summary>
	<div class="inner">
		<dl class="facts">
			<dt>Laboratory: E. coli</dt><dd>{num(s.n_lab_ecoli ?? 0)}</dd>
			<dt>Laboratory: chemical over its limit</dt><dd>{num(s.n_lab_chem ?? 0)}{#if s.n_lab_chem} <span class="meta">({chemList(s)})</span>{/if}</dd>
			<dt>Supplier: water was or may have been unsafe</dt><dd>{num(s.n_sup_unsafe ?? 0)}</dd>
			<dt>Supplier: result over a limit</dt><dd>{num(s.n_sup_mav ?? 0)}</dd>
		</dl>
		<p class="note">Laboratories and suppliers notify the regulator separately, so one event can appear in both counts.</p>
	</div>
</details>

<details class="section">
	<summary>Notices to consumers, {year} <small>{(s.tmp_n ?? 0) + (s.lt_n ?? 0) || 'none'}</small></summary>
	<div class="inner">
		<table>
			<thead><tr><th>Kind</th><th class="n">Temporary</th><th class="n">Long-term</th></tr></thead>
			<tbody>
				<tr><td>Boil water</td><td class="n">{s.tmp_boil ?? 0}</td><td class="n">{s.lt_boil ?? 0}</td></tr>
				<tr><td>Do not drink</td><td class="n">{s.tmp_dnd ?? 0}</td><td class="n">{s.lt_dnd ?? 0}</td></tr>
				<tr><td>Do not use</td><td class="n">{s.tmp_dnu ?? 0}</td><td class="n">{s.lt_dnu ?? 0}</td></tr>
				<tr><td>Informational</td><td class="n">{s.tmp_info ?? 0}</td><td class="n">{s.lt_info ?? 0}</td></tr>
			</tbody>
		</table>
		<p class="note">Long-term notices still in force on 31 December {year}: {s.lt_end ?? 0}. Days in {year} with a notice in force: {s.advisory_days ?? 0}. The data gives no dates for individual notices.</p>
	</div>
</details>

<details class="section">
	<summary>About this record</summary>
	<div class="inner">
		<dl class="facts">
			<dt>Supply ID</dt><dd>{s.id}</dd>
			<dt>Supplier</dt><dd>{s.supplier}{s.category ? ` (${s.category})` : ''}</dd>
			<dt>Type</dt><dd>{s.supply_type}</dd>
			<dt>People served</dt><dd>{s.pop ? num(s.pop) : 'not reported'} <span class="meta">(reported by the supplier)</span></dd>
			<dt>Region</dt><dd><a href="/nz/region/{s.region_slug}">{s.region_name}</a></dd>
			<dt>Compliance pathway</dt><dd>{pathwayText(s.pathway)}</dd>
			<dt>Drinking water safety plan</dt><dd>{s.dwsp ? DWSP[s.dwsp] : '–'}</dd>
			<dt>Barriers on the register</dt><dd>bacteria {flagText[s.bacteria_barrier ?? 'undetermined']}; protozoa {flagText[s.protozoa_barrier ?? 'undetermined']}; residual disinfection {flagText[s.residual_barrier ?? 'undetermined']}</dd>
			{#if s.sources_continuous}<dt>Sources monitored continuously</dt><dd>{s.sources_continuous}</dd>{/if}
		</dl>
	</div>
</details>

<p class="note" style="margin-top:22px">
	Source: Water Services Authority – Taumata Arowai, Drinking Water Regulation Report {year} unit record data (CC BY 4.0).
	<a href={dataUrl(`intl/nz/supply/${s.id}.json`)}>This record as JSON</a> ·
	<a href="/nz#bottom-line">How the bottom line is decided</a> ·
	<a href="/corrections">Report an error</a>
</p>

<style>
	.grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(215px, 1fr)); gap: 10px; margin: 10px 0 4px; }
	.actions ul { list-style: none; padding: 0; margin: 0; display: grid; gap: 8px; }
	.actions li { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); padding: 12px 14px; font-size: 14.5px; }
	table { font-size: 13.5px; }
	.verdict { display: inline-flex; align-items: center; gap: 5px; }
</style>
