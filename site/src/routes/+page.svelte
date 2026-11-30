<script lang="ts">
	import Footer from '$lib/components/Footer.svelte';
	import Search from '$lib/components/Search.svelte';
	import StatusIcon from '$lib/components/StatusIcon.svelte';
	import { CONTAMINANTS } from '$lib/contaminants';
	import { num } from '$lib/format';
	let { data } = $props();
	const n = $derived(data.meta.national);
	const okN = $derived(n.cws - n.cws_act - n.cws_watch);
	const share = (k: number) => Math.round((100 * k) / n.cws);
</script>

<svelte:head>
	<title>Water Atlas — what’s in your tap water?</title>
	<meta name="description" content="Enter your address or ZIP code to see who supplies your tap water, what has been found in it, and what to do about it. Free, from public EPA records, for every community water system in the United States." />
</svelte:head>

<main id="main">
	<section class="hero">
		<div class="in">
			<h1>What’s in your tap water?</h1>
			<p class="lede">Enter your address or ZIP code to see who supplies your water, what tests have found in it, and whether there is anything you should do.</p>
			<div class="search"><Search variant="hero" /></div>
			<p class="trust">Free · built on public EPA records · no sign-up · your address is not stored</p>
			<nav class="browse" aria-label="Browse the map">
				<a class="all" href="/map#us">
					<svg viewBox="0 0 24 24" width="17" height="17" aria-hidden="true"><path d="M9 4 3 6v14l6-2 6 2 6-2V4l-6 2-6-2zm0 2.2 6 2v11.6l-6-2V6.2z" fill="currentColor" /></svg>
					Browse the map
				</a>
				<a href="/map#fr">France</a><a href="/map#ie">Ireland</a><a href="/map#dk">Denmark</a><a href="/map#in">India</a>
			</nav>
		</div>
	</section>

	<section class="band">
		<div class="in">
			<h2>What you get</h2>
			<div class="steps">
				<div>
					<span class="num">1</span>
					<h3>Your utility, named</h3>
					<p>We match your address to the water system that serves it, and tell you where that water comes from.</p>
				</div>
				<div>
					<span class="num">2</span>
					<h3>A plain bottom line</h3>
					<p>One of three clear answers, with the reasons: no concerns on record, worth knowing, or needs attention.</p>
				</div>
				<div>
					<span class="num">3</span>
					<h3>Contaminant by contaminant</h3>
					<p>Lead, PFAS, arsenic, nitrate and more: measured levels against the legal limit, and what to do if one is high.</p>
				</div>
			</div>
		</div>
	</section>

	<section>
		<div class="in">
			<h2>How the country’s water systems stand</h2>
			<p class="sub">{num(n.cws)} community water systems serve about {num(n.cws_pop / 1e6)} million people. From regulators’ records through {data.meta.sdwis_asof}:</p>
			<div class="standing">
				<div class="ok">
					<StatusIcon tone="ok" size={26} />
					<b>{share(okN)}%</b><span>No concerns on record</span><small>{num(okN)} systems</small>
				</div>
				<div class="watch">
					<StatusIcon tone="watch" size={26} />
					<b>{share(n.cws_watch)}%</b><span>Worth knowing</span><small>{num(n.cws_watch)} systems with a finding in five years</small>
				</div>
				<div class="act">
					<StatusIcon tone="act" size={26} />
					<b>{share(n.cws_act)}%</b><span>Needs attention</span><small>{num(n.cws_act)} systems with a current problem</small>
				</div>
			</div>
			<div class="split">
				<a class="card" href="/map#us">
					<h3>Explore the map →</h3>
					<p>Every US county, coloured by violations, PFAS, lead, water source or private wells — plus France, Ireland, Denmark and India.</p>
				</a>
				<a class="card" href="/changes">
					<h3>What’s new →</h3>
					<p>{num(n.new_hb_violations)} health-based violations were newly reported in the latest EPA update.</p>
				</a>
				<a class="card" href="/wells">
					<h3>On a private well? →</h3>
					<p>Wells are not covered by any of these records. What to test for, and how often.</p>
				</a>
			</div>
		</div>
	</section>

	<section class="band">
		<div class="in">
			<h2>Outside the United States</h2>
			<p class="sub">Built the same way from each country’s own official data. The bottom line there rests on test results, because no other country publishes a record of legal violations.</p>
			<div class="split four">
				<a class="card" href="/fr"><h3>France →</h3><p>Every official tap-water sample since 2023, for 23,000 supply zones and every commune.</p></a>
				<a class="card" href="/ie"><h3>Ireland →</h3><p>EPA test results and the list of supplies needing corrective action, for 692 public supply zones.</p></a>
				<a class="card" href="/dk"><h3>Denmark →</h3><p>Test results for 2,195 waterworks from the national drinking-water database.</p></a>
				<a class="card" href="/in"><h3>India →</h3><p>Groundwater quality by district from 13,600 monitoring wells. Context, not tap water.</p></a>
			</div>
		</div>
	</section>

	<section>
		<div class="in">
			<h2>Understand what you’re reading</h2>
			<p class="sub">Plain-language guides: what each contaminant is, the legal limit, and what a household can do.</p>
			<ul class="chips">
				{#each CONTAMINANTS as c (c.slug)}<li><a href="/contaminants/{c.slug}">{c.name.replace(/ \(.*/, '')}</a></li>{/each}
			</ul>
		</div>
	</section>
</main>
<Footer meta={data.meta} />

<style>
	.in { max-width: 1040px; margin: 0 auto; padding: 0 18px; }
	section { padding: 34px 0; }
	.band { background: var(--band); border-block: 1px solid var(--line); }
	h2 { margin-top: 0; font-size: 24px; }
	.hero { padding: 40px 0 48px; margin-top: calc(-1 * var(--header-h-home, 58px)); padding-top: calc(48px + var(--header-h-home, 58px)); text-align: center;
		background: var(--tint); border-bottom: 1px solid #cfe0ea; }
	.hero h1 { font-size: clamp(34px, 6vw, 52px); letter-spacing: -0.035em; margin-bottom: 14px; }
	.lede { font-size: clamp(16px, 2.2vw, 19px); color: var(--muted); max-width: 620px; margin: 0 auto 26px; }
	.search { max-width: 680px; margin: 0 auto; }
	.trust { margin: 18px 0 0; font-size: 13px; color: var(--muted); }

	.steps { display: grid; grid-template-columns: repeat(3, 1fr); gap: 22px; }
	.steps h3 { margin: 10px 0 4px; font-size: 17px; }
	.steps p { color: var(--muted); margin: 0; }
	.num { display: inline-grid; place-items: center; width: 32px; height: 32px; border-radius: 50%; background: var(--accent); color: #fff; font-weight: 700; }

	.standing { display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; margin: 16px 0 22px; }
	.standing > div { border-radius: var(--radius); padding: 16px; border: 1px solid; display: grid; gap: 2px; }
	.standing b { font-size: 34px; line-height: 1.1; letter-spacing: -0.02em; margin-top: 8px; }
	.standing span { font-weight: 650; }
	.standing small { color: var(--muted); font-size: 13px; }
	.standing .ok { background: var(--ok-bg); border-color: var(--ok-line); }
	.standing .watch { background: var(--watch-bg); border-color: var(--watch-line); }
	.standing .act { background: var(--act-bg); border-color: var(--act-line); }

	.split { display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; }
	.split.four { grid-template-columns: repeat(4, 1fr); margin-top: 16px; }
	.card { background: var(--surface); border: 1px solid var(--line); border-top: 3px solid var(--accent); border-radius: var(--radius); padding: 16px; text-decoration: none; color: var(--ink); }
	.card:hover { border-color: var(--accent); color: var(--ink); background: #fbfdfe; }
	.card:hover h3 { text-decoration: underline; text-underline-offset: 3px; }
	.card h3 { margin: 0 0 4px; color: var(--accent); }
	.card p { margin: 0; color: var(--muted); font-size: 14.5px; }

	.chips { list-style: none; padding: 0; margin: 14px 0 0; display: flex; flex-wrap: wrap; gap: 8px; }
	.chips a { display: block; padding: 7px 13px; border: 1px solid var(--border-strong); border-radius: 6px; background: var(--surface); text-decoration: none; color: var(--ink); font-size: 14.5px; }
	.chips a:hover { border-color: var(--accent); color: var(--accent); }
	@media (max-width: 760px) {
		.steps, .standing, .split, .split.four { grid-template-columns: 1fr; }
		section { padding: 26px 0; }
	}
	.browse { display: flex; flex-wrap: wrap; justify-content: center; align-items: center; gap: 8px; margin-top: 18px; }
	.browse a { padding: 6px 12px; border-radius: 6px; border: 1px solid var(--border-strong); background: var(--surface); color: var(--ink); text-decoration: none; font-size: 14.5px; }
	.browse a:hover { border-color: var(--accent); color: var(--accent-ink); }
	.browse .all { display: inline-flex; align-items: center; gap: 7px; background: var(--accent); border-color: var(--accent); color: #fff; font-weight: 650; box-shadow: 0 2px 0 var(--accent-ink); }
	.browse .all:hover { background: var(--accent-ink); color: #fff; }
</style>
