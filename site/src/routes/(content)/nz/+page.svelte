<script lang="ts">
	import MapLink from '$lib/components/MapLink.svelte';
	import StatusIcon from '$lib/components/StatusIcon.svelte';
	import { longDate, num, pct } from '$lib/format';
	import { LINKS, NZ_TITLE, type NzStatus } from '$lib/intl/nz';
	import NzSearch from '$lib/intl/nz/NzSearch.svelte';

	let { data } = $props();
	const m = $derived(data.nz);
	const c = $derived(m.counts);
	const levels: NzStatus[] = ['act', 'watch', 'ok', 'unknown'];
	const count = (l: NzStatus) => c[`status_${l}`] ?? 0;
	const ppl = (l: NzStatus) => c[`people_${l}`] ?? 0;
</script>

<svelte:head>
	<title>New Zealand drinking water by supply · Water Atlas</title>
	<meta name="description" content="Boil-water notices, E. coli and chemical notifications, treatment barriers and rules compliance for every registered drinking-water supply in New Zealand, from the water regulator’s {m.year} data." />
</svelte:head>

<p class="crumbs"><a href="/international">Countries</a> › New Zealand</p>
<p class="eyebrow">Outside the US</p>
<h1>New Zealand <span class="mi" lang="mi">Aotearoa</span></h1>
<MapLink region="nz" />

<h2>What this covers</h2>
<p>
	All {num(c.supplies)} drinking-water supplies registered with the water services regulator, the Water Services
	Authority – <span lang="mi">Taumata Arowai</span>, at the end of {m.year}: town and city networks, school and
	marae supplies, campsites, water carriers and other self-supplied buildings, run by {num(c.suppliers)} suppliers
	and reported to serve about {num(c.people)} people. For each one: notices to consumers (such as boil-water
	notices), laboratory notifications of E. coli or chemicals above the legal limit, the treatment barriers on the
	register, and, for the {num(c.in_rules)} council and government supplies, how the supplier reported performing
	against the Drinking Water Quality Assurance Rules. The data covers the calendar year {m.year}; the regulator
	published it on {longDate(m.published)}.
</p>

<h2>What it does not cover</h2>
<ul>
	<li>Test results. The regulator publishes counts of notifications, not the measured values, so no page here shows a level of anything in the water.</li>
	<li>Today’s situation. These are records for {m.year}; a notice may have been lifted or issued since. Your supplier and council announce current notices.</li>
	<li>Rules performance for the {num(c.private)} private and community supplies: the regulator publishes it for council and government supplies only.</li>
	<li>Supplies not yet registered, and domestic self-supplies such as a household’s own bore or rain tank (about 16% of people, according to the regulator).</li>
	<li>Exact service areas. Supplies are shown by region; the regulator publishes no supply boundaries.</li>
</ul>

<h2 id="bottom-line">How the bottom line is decided</h2>
<p>{m.status_rule}</p>
<p class="note">
	Limits (maximum acceptable values) are the ones the regulator quotes in its
	<a href={m.report_url} target="_blank" rel="noopener">Drinking Water Regulation Report {m.year}</a>.
	For what a notice or a finding means for your health, see the regulator’s pages
	<a href={LINKS.public} target="_blank" rel="noopener">for the public</a>, such as
	<a href={LINKS.boil} target="_blank" rel="noopener">staying safe during a boil-water notice</a>.
</p>

<h2>Sources and licences</h2>
<ul>
	{#each m.sources as s (s.url)}
		<li><a href={s.url} target="_blank" rel="noopener">{s.name}</a> — {s.publisher}. Licence: <a href={s.licence_url} target="_blank" rel="noopener">{s.licence}</a>. Retrieved {longDate(s.retrieved)}.<br /><span class="meta">{s.attribution}</span></li>
	{/each}
</ul>
<p class="note">The summaries and the bottom line on these pages are Water Atlas’s reading of the regulator’s records; they are not the regulator’s own verdicts and are not endorsed by it. Report errors on the <a href="/corrections">corrections page</a>.</p>

<NzSearch />

<h2>Supplies by bottom line, {m.year}</h2>
<div class="levels">
	{#each levels as l (l)}
		<div class="lv {l}"><StatusIcon tone={l} size={22} /><div><b>{num(count(l))}</b> <span>{NZ_TITLE[l]}</span><span class="meta">{pct((100 * count(l)) / c.supplies)} of supplies · {num(ppl(l))} people</span></div></div>
	{/each}
</div>
<p class="note">
	People are as the suppliers reported them, and {num(c.no_pop)} supplies (water carriers and community drinking-water stations) report none, so these figures are approximate.
	Behind “needs attention”: {num(c.lt_advisory_end)} supplies with a long-term notice still in force at the end of {m.year},
	{num(c.barrier_missing)} missing a required treatment barrier against bacteria or protozoa, and {num(c.germ_rules_failed)}
	that met under 95% of the germ treatment rules (a supply can have more than one). In {m.year} laboratories notified
	E. coli {num(c.lab_ecoli)} times in {num(c.with_ecoli)} supplies, and a chemical above its limit {num(c.lab_chem)} times in {num(c.with_chem)} supplies.
</p>

<h2>By region</h2>
<div class="scroll">
	<table>
		<thead><tr><th>Region</th><th class="n">Supplies</th><th class="n">Needs attention</th><th class="n">Worth knowing</th><th class="n">No concerns</th><th class="n">No reports</th></tr></thead>
		<tbody>
			{#each m.regions as r (r.code)}
				<tr><td><a href="/nz/region/{r.slug}">{r.name}</a></td><td class="n">{num(r.supplies)}</td><td class="n">{num(r.act ?? 0)}</td><td class="n">{num(r.watch ?? 0)}</td><td class="n">{num(r.ok ?? 0)}</td><td class="n">{num(r.unknown ?? 0)}</td></tr>
			{/each}
		</tbody>
	</table>
</div>

<h2>By type of supplier</h2>
<div class="scroll">
	<table>
		<thead><tr><th>Supplier</th><th class="n">Supplies</th><th class="n">Needs attention</th><th class="n">Worth knowing</th><th class="n">No concerns</th><th class="n">No reports</th></tr></thead>
		<tbody>
			{#each m.by_category as r (r.category)}
				<tr><td>{r.category}</td><td class="n">{num(r.supplies)}</td><td class="n">{num(r.act)}</td><td class="n">{num(r.watch)}</td><td class="n">{num(r.ok)}</td><td class="n">{num(r.unknown)}</td></tr>
			{/each}
		</tbody>
	</table>
</div>
<p class="note">Counts, not a ranking: regions and suppliers differ in size, sources and what they must report. “No concerns” is possible only for council and government supplies, because only they have published rules reports.</p>

<style>
	.mi { font-weight: 400; color: var(--muted); font-size: 0.6em; margin-left: 6px; }
	.levels { display: grid; grid-template-columns: repeat(auto-fill, minmax(190px, 1fr)); gap: 8px; margin: 10px 0; }
	.lv { display: flex; gap: 10px; align-items: center; border: 1px solid var(--line); border-radius: var(--radius); padding: 10px 12px; background: var(--surface); }
	.lv b { font-size: 20px; display: block; }
	.lv span { display: block; font-size: 13.5px; }
	.scroll { overflow-x: auto; }
</style>
