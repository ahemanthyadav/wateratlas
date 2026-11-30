<script lang="ts">
	import '../app.css';
	import { page } from '$app/state';
	import { afterNavigate } from '$app/navigation';
	import Search from '$lib/components/Search.svelte';
	import { CONTINENTS, countryOf, live } from '$lib/intl/countries';
	let { children } = $props();

	const COUNTRIES: [string, string][] = [['/', 'United States'], ...live().map((c): [string, string] => [`/${c.cc}`, c.name])];
	// The Countries menu, grouped by continent.
	const GROUPS = CONTINENTS.map((k) => ({
		name: k,
		items: [...(k === 'Americas' ? [['/', 'United States'] as [string, string]] : []),
			...live().filter((c) => c.continent === k).map((c): [string, string] => [`/${c.cc}`, c.name])]
	})).filter((g) => g.items.length);
	const LINKS = [['/contaminants', 'Contaminants'], ['/wells', 'Private wells'], ['/about', 'About']] as const;

	const beacon = import.meta.env.VITE_CF_BEACON_TOKEN as string | undefined;
	const site = ((import.meta.env.VITE_SITE_URL as string | undefined) ?? '').replace(/\/$/, '');
	const path = $derived(page.url.pathname);
	const home = $derived(path === '/');
	// Country sections have their own local search; the header one is US-only.
	const cc = $derived(countryOf(path));
	const usPage = $derived(['/county', '/utility', '/state'].some((p) => path.startsWith(p)));
	const mapHref = $derived(cc ? `/map#${cc}` : '/map');
	const country = $derived(cc ? COUNTRIES.find(([h]) => h === `/${cc}`)?.[1] : usPage ? 'United States' : null);

	let menuOpen = $state(false);
	let countriesEl: HTMLDetailsElement | undefined = $state();
	afterNavigate(() => {
		menuOpen = false;
		if (countriesEl) countriesEl.open = false;
	});
	const here = (href: string) => (href === '/' ? false : path === href || path.startsWith(href + '/'));
</script>

<svelte:head>
	<!-- Link previews. Most services fall back to the page's own title and description. -->
	<meta property="og:site_name" content="Water Atlas" />
	<meta property="og:type" content="website" />
	<meta property="og:image" content="{site}/og.png" />
	<meta name="twitter:card" content="summary_large_image" />
	{#if site}<link rel="canonical" href="{site}{home ? '' : path}" />{/if}
	{#if beacon}
		<!-- Cloudflare Web Analytics: cookieless, no personal data. -->
		<script defer src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon={JSON.stringify({ token: beacon })}></script>
	{/if}
</svelte:head>

<svelte:window onkeydown={(e) => { if (e.key === 'Escape') { menuOpen = false; if (countriesEl) countriesEl.open = false; } }} />

<a class="skip" href="#main">Skip to content</a>
<header class="top" class:home>
	<div class="bar">
		<a class="brand" href="/" aria-label="Water Atlas home">
			<svg viewBox="0 0 64 64" width="28" height="28" aria-hidden="true"><rect width="64" height="64" rx="12" fill="#0b5d84" /><path d="M32 12c8 10 13 17 13 24a13 13 0 0 1-26 0c0-7 5-14 13-24z" fill="#fff" /></svg>
			<span>Water Atlas</span>
		</a>
		{#if country}<span class="where">{country}</span>{/if}
		{#if !home && !cc}<div class="find"><Search variant="compact" /></div>{/if}

		<nav class="main" aria-label="Main">
			<a href={mapHref} aria-current={path.startsWith('/map') ? 'page' : undefined}>Map</a>
			<details class="countries" bind:this={countriesEl}>
				<summary aria-current={cc || path === '/international' ? 'page' : undefined}>Countries</summary>
				<ul>
					{#each GROUPS as g (g.name)}
						<li class="grp">{g.name}</li>
						{#each g.items as [href, name] (href)}
							<li><a {href} aria-current={(href === '/' ? usPage : here(href)) ? 'page' : undefined}>{name}</a></li>
						{/each}
					{/each}
					<li class="sep"><a href="/international">How countries compare</a></li>
				</ul>
			</details>
			{#each LINKS as [href, label] (href)}
				<a {href} aria-current={here(href) ? 'page' : undefined}>{label}</a>
			{/each}
		</nav>

		<button class="menu" aria-expanded={menuOpen} aria-controls="menu" onclick={() => (menuOpen = !menuOpen)}>
			<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true">
				{#if menuOpen}<path d="M6 6l12 12M18 6 6 18" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" />
				{:else}<path d="M4 7h16M4 12h16M4 17h16" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" />{/if}
			</svg>
			Menu
		</button>
	</div>

	{#if menuOpen}
		<div id="menu" class="sheet">
			<a class="btn" href={mapHref}>Open the map</a>
			<p class="label">Countries</p>
			<ul>
				{#each COUNTRIES as [href, name] (href)}<li><a {href}>{name}</a></li>{/each}
				<li><a href="/international">How countries compare</a></li>
			</ul>
			<p class="label">Learn</p>
			<ul>
				{#each LINKS as [href, label] (href)}<li><a {href}>{label}</a></li>{/each}
				<li><a href="/data">Download the data</a></li>
			</ul>
		</div>
	{/if}
</header>
{@render children()}

<style>
	.top { background: var(--surface); border-bottom: 1px solid var(--line); position: relative; z-index: 20; box-shadow: inset 0 3px 0 var(--accent); }
	.top.home { background: transparent; border-bottom-color: transparent; }
	.bar { min-height: 58px; display: flex; align-items: center; gap: 16px; padding: 8px 20px 6px; }
	.brand { display: flex; align-items: center; gap: 10px; font-weight: 750; font-size: 18px; color: var(--ink); text-decoration: none; letter-spacing: -0.015em; white-space: nowrap; }
	.where { font-size: 13px; font-weight: 600; color: var(--accent-ink); background: var(--tint); padding: 3px 9px; border-radius: 4px; white-space: nowrap; }
	.find { flex: 1; max-width: 440px; position: relative; }

	.main { display: flex; align-items: center; gap: 4px; margin-left: auto; white-space: nowrap; }
	.main > a, .countries > summary { color: var(--ink); text-decoration: none; font-size: 15px; font-weight: 550; padding: 8px 11px; border-radius: 4px; cursor: pointer; }
	.main > a:hover, .countries > summary:hover { background: var(--band); color: var(--ink); }
	.main > a[aria-current], .countries > summary[aria-current] { box-shadow: inset 0 -3px 0 var(--accent); border-radius: 0; }
	.countries { position: relative; }
	.countries > summary { list-style: none; display: flex; align-items: center; gap: 6px; }
	.countries > summary::-webkit-details-marker { display: none; }
	.countries > summary::after { content: ''; width: 6px; height: 6px; border-right: 2px solid currentColor; border-bottom: 2px solid currentColor; transform: rotate(45deg) translateY(-2px); }
	.countries[open] > summary::after { transform: rotate(-135deg) translateY(-1px); }
	.countries ul { position: absolute; right: 0; top: calc(100% + 6px); min-width: 230px; list-style: none; margin: 0; padding: 6px; background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); box-shadow: var(--shadow-lg); }
	.countries li a { display: block; padding: 8px 10px; border-radius: 4px; color: var(--ink); text-decoration: none; }
	.countries li a:hover { background: var(--band); }
	.countries li a[aria-current] { font-weight: 700; box-shadow: inset 3px 0 0 var(--accent); }
	.countries ul { max-height: calc(100dvh - 80px); overflow-y: auto; }
	.countries li.grp { font-size: 11.5px; letter-spacing: 0.08em; text-transform: uppercase; color: var(--muted); font-weight: 700; padding: 8px 10px 2px; }
	.countries li.sep { border-top: 1px solid var(--line); margin-top: 4px; padding-top: 4px; }

	.menu { display: none; margin-left: auto; align-items: center; gap: 6px; font-weight: 600; border: 1px solid var(--border-strong); padding: 6px 10px; }
	.sheet { position: absolute; left: 0; right: 0; top: 100%; background: var(--surface); border-bottom: 1px solid var(--line); box-shadow: var(--shadow-lg); padding: 14px 20px 20px; }
	.sheet ul { list-style: none; padding: 0; margin: 0 0 6px; }
	.sheet li a { display: block; padding: 9px 0; border-bottom: 1px solid var(--line); color: var(--ink); text-decoration: none; font-weight: 550; }
	.sheet .label { margin: 16px 0 2px; font-size: 12px; letter-spacing: 0.08em; text-transform: uppercase; color: var(--muted); font-weight: 700; }

	@media (max-width: 1100px) {
		.main { display: none; }
		.menu { display: inline-flex; }
	}
	@media (max-width: 900px) {
		.bar { flex-wrap: wrap; gap: 6px 12px; align-content: center; }
		.find { order: 3; flex-basis: 100%; max-width: none; }
	}
	@media (max-width: 420px) {
		.where { display: none; }
	}
</style>
