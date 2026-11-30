<script lang="ts">
	import { onMount } from 'svelte';
	import { goto } from '$app/navigation';
	import { dataUrl } from '$lib/data';
	import { num, title } from '$lib/format';
	import { locate } from '$lib/lookup';
	import { ui } from '$lib/ui.svelte';
	import { candidates, loadPostcodes, lookup, type PostcodeFile } from '$lib/intl/postcode';

	// 'hero' is the large box on the landing page; 'compact' sits in the header.
	let { variant = 'compact' }: { variant?: 'hero' | 'compact' } = $props();

	type CountyRow = [fips: string, label: string, pop: number];
	type SystemRow = [pwsid: string, name: string, state: string, county: string, pop: number];
	interface Hit { href: string; label: string; sub: string; zip?: string; lookIn?: string }
	// ZIP -> [lon, lat] of the ZIP area's interior point (null if it has no area, e.g. PO
	// boxes), then the community systems that report serving it. Looked up in the browser:
	// a ZIP typed here is never sent anywhere.
	type ZipRow = [lon: number | null, lat: number | null, systems: string[]];
	const ZIP = /^(\d{5})(-\d{4})?$/;

	let q = $state('');
	let msg = $state('');
	let busy = $state(false);
	let open = $state(false);
	let active = $state(-1);
	let counties = $state.raw<CountyRow[]>([]);
	let systems = $state.raw<SystemRow[] | null>(null);
	let loadingSystems = false;
	let zips = $state.raw<Record<string, ZipRow> | null>(null);
	let zipsLoading: Promise<void> | null = null;

	// Other countries' postcodes (docs/INTERNATIONAL.md, "Postcode search"). A 5-digit code
	// is first a US ZIP; France, Spain, Estonia and South Korea also use 5 digits, so their
	// (large) files load only when the visitor picks that country. Other formats load the
	// matching countries' files straight away. All lookups stay in the browser.
	let pcFiles = $state.raw<Record<string, PostcodeFile | null>>({});
	let pcForced = $state.raw<Set<string>>(new Set());
	const pcCands = $derived(candidates(q));
	const isZipLike = $derived(ZIP.test(q.trim()));
	const pcWanted = $derived(pcCands.filter((c) => !isZipLike || pcForced.has(c.cc)).map((c) => c.cc));
	$effect(() => {
		for (const cc of pcWanted) {
			if (!(cc in pcFiles)) loadPostcodes(cc).then((f) => { pcFiles = { ...pcFiles, [cc]: f }; });
		}
	});
	const pcHits = $derived.by((): Hit[] => {
		const out: Hit[] = [];
		for (const c of pcCands) {
			const file = pcFiles[c.cc];
			if (!pcWanted.includes(c.cc)) {
				out.push({ href: '#', lookIn: c.cc, label: `Look up ${q.trim()} in ${c.name}`, sub: `As a ${c.label}, not a US ZIP code` });
				continue;
			}
			if (!file) continue;
			const r = lookup(file, q);
			for (const [href, label, note] of r?.targets.slice(0, 4) ?? []) {
				out.push({ href, label, sub: `${c.name} · ${c.label} ${r!.code}${note ? ` · ${note}` : ''}` });
			}
		}
		return out;
	});
	const listId = $derived(`suggest-${variant}`);

	onMount(async () => {
		counties = await fetch(dataUrl('index/counties.json')).then((r) => r.json());
	});

	// 49k utility names are only fetched once someone starts typing.
	async function needSystems() {
		if (systems || loadingSystems) return;
		loadingSystems = true;
		systems = await fetch(dataUrl('index/systems.json')).then((r) => r.json());
	}

	function needZips(): Promise<void> {
		zipsLoading ??= fetch(dataUrl('index/zips.json')).then((r) => r.json()).then((d) => { zips = d; });
		return zipsLoading;
	}

	const sysName = (p: string) => systems?.find((u) => u[0] === p);

	const usHits = $derived.by((): Hit[] => {
		const s = q.trim().toLowerCase();
		const z = s.match(ZIP)?.[1];
		if (z) {
			const row = zips?.[z];
			if (!zips) return [];
			if (!row) return [];
			const out: Hit[] = [];
			if (row[0] != null) out.push({ href: '#', zip: z, label: `ZIP ${z}`, sub: 'Show the utilities around the centre of this ZIP area' });
			for (const p of row[2].slice(0, 5)) {
				const u = sysName(p);
				if (u) out.push({ href: `/utility/${p}`, label: title(u[1]), sub: `Utility that reports serving ZIP ${z} · ${num(u[4])} people` });
			}
			return out;
		}
		if (s.length < 2 || /^\d/.test(s)) return [];
		const starts = counties.filter((c) => c[1].toLowerCase().startsWith(s));
		const inside = starts.length < 4 ? counties.filter((c) => !c[1].toLowerCase().startsWith(s) && c[1].toLowerCase().includes(s)) : [];
		const out: Hit[] = [...starts, ...inside].slice(0, 4).map((c) => ({ href: `/county/${c[0]}`, label: c[1], sub: 'County' }));
		if (systems && s.length >= 3) {
			let n = 0;
			for (const u of systems) {
				if (u[1].toLowerCase().includes(s)) {
					out.push({ href: `/utility/${u[0]}`, label: title(u[1]), sub: `Utility · ${[u[3], u[2]].filter(Boolean).join(', ')} · ${num(u[4])} people` });
					if (++n >= 5) break;
				}
			}
		}
		return out;
	});

	const hits = $derived([...usHits, ...pcHits]);

	function geocode(address: string): Promise<{ x: number; y: number; label: string } | null> {
		// US Census Bureau geocoder (JSONP). The address goes to census.gov and nowhere else;
		// this site does not log it.
		return new Promise((resolve, reject) => {
			const cb = 'wa_cb_' + Date.now();
			const s = document.createElement('script');
			const w = window as unknown as Record<string, unknown>;
			const done = () => { delete w[cb]; s.remove(); clearTimeout(t); };
			const t = setTimeout(() => { done(); reject(new Error('timeout')); }, 15000);
			w[cb] = (data: { result?: { addressMatches?: { coordinates: { x: number; y: number }; matchedAddress?: string }[] } }) => {
				done();
				const m = data?.result?.addressMatches?.[0];
				resolve(m ? { ...m.coordinates, label: m.matchedAddress ?? 'that address' } : null);
			};
			s.onerror = () => { done(); reject(new Error('network')); };
			s.src = 'https://geocoding.geo.census.gov/geocoder/locations/onelineaddress?benchmark=Public_AR_Current&format=jsonp&callback=' +
				cb + '&address=' + encodeURIComponent(address);
			document.head.appendChild(s);
		});
	}

	// One utility at the point: go straight to its report. Several, or none: the
	// county page lists them (or explains why there is no match).
	async function goToPoint(pt: [number, number], label: string) {
		const { fips, systems: found } = await locate(pt);
		if (!fips) { msg = 'That location is outside the areas covered here.'; return; }
		ui.spot = { pt, label, fips, systems: found };
		q = '';
		await goto(found.length === 1 ? `/utility/${found[0]}` : `/county/${fips}`);
	}

	// A ZIP covers many streets and often several utilities. Candidates are the utilities
	// that report serving it plus those whose mapped area covers its centre; only when that
	// is exactly one do we go straight to its report.
	async function goToZip(z: string) {
		busy = true; msg = '';
		try {
			await needZips();
			const row = zips?.[z];
			if (!row) { msg = `We have no record of ZIP ${z}. Check the number, or enter a street address.`; return; }
			const [lon, lat, listed] = row;
			if (lon == null || lat == null) {
				if (listed.length === 1) { q = ''; await goto(`/utility/${listed[0]}`); return; }
				msg = listed.length
					? `ZIP ${z} has no area on the map (it may be PO boxes only). The utilities that report serving it are listed above; or enter a street address.`
					: `ZIP ${z} has no area on the map and no utility reports serving it. Enter a street address instead.`;
				open = true;
				return;
			}
			const pt: [number, number] = [lon, lat];
			const { fips, systems: found } = await locate(pt);
			if (!fips) { msg = 'That ZIP is outside the areas covered here.'; return; }
			const cands = [...new Set([...found, ...listed])];
			ui.spot = { pt, label: `the centre of ZIP ${z}`, fips, systems: cands, zip: z };
			q = '';
			await goto(cands.length === 1 ? `/utility/${cands[0]}` : `/county/${fips}`);
		} finally { busy = false; }
	}

	async function submit(e: SubmitEvent) {
		e.preventDefault();
		const s = q.trim();
		if (!s || busy) return;
		open = false;
		if (active >= 0 && hits[active]) { go(hits[active]); return; }
		const z = s.match(ZIP)?.[1];
		if (z) {
			await needZips();
			if (!zips?.[z] && pcCands.length) {
				open = true;
				msg = `${z} is not a US ZIP code. Pick a country below to look it up as a postcode.`;
				return;
			}
			await goToZip(z);
			return;
		}
		// Another country's postcode (e.g. an Indian PIN code): never sent to the address service.
		if (pcCands.length) {
			busy = true;
			try {
				const files = await Promise.all(pcCands.map((c) => loadPostcodes(c.cc)));
				pcFiles = { ...pcFiles, ...Object.fromEntries(pcCands.map((c, i) => [c.cc, files[i]])) };
				// An exact match of a country's whole format (e.g. a 6-digit Indian PIN) outranks a
				// country that only reads the first digits (Taiwan); those stay in the list.
				const per = pcCands.map((c, i) => ({ c, t: files[i] ? lookup(files[i]!, s)?.targets ?? [] : [] }));
				const exact = per.filter((x) => x.c.exact).flatMap((x) => x.t);
				const targets = exact.length ? exact : per.flatMap((x) => x.t);
				if (targets.length === 1) { q = ''; msg = ''; await goto(targets[0][0]); return; }
				if (targets.length > 1) { open = true; msg = 'That postcode covers several places: choose one above.'; return; }
				msg = `No area is known for postcode ${s} in ${pcCands.map((c) => c.name).join(' or ')}. Check the number, or type a place name.`;
				return;
			} finally { busy = false; }
		}
		if (!/\d/.test(s) && hits.length) { go(hits[0]); return; }
		busy = true; msg = 'Looking up that address…';
		try {
			const m = await geocode(s);
			if (!m) { msg = 'We couldn’t find that address. Try “123 Main St, City, ST”, a ZIP or postcode, or a county or utility name.'; return; }
			msg = '';
			await goToPoint([m.x, m.y], title(m.label.split(',').slice(0, 2).join(',')));
		} catch {
			msg = 'The address service did not respond. Try again, or type a county or utility name.';
		} finally { busy = false; }
	}

	function go(h: Hit) {
		if (h.lookIn) { pcForced = new Set([...pcForced, h.lookIn]); open = true; active = -1; return; }
		open = false; msg = ''; active = -1;
		if (h.zip) { goToZip(h.zip); return; }
		q = '';
		goto(h.href);
	}

	function locateMe() {
		if (!navigator.geolocation) { msg = 'Location is not available in this browser.'; return; }
		busy = true; msg = 'Finding your location…';
		navigator.geolocation.getCurrentPosition(
			async (p) => { msg = ''; try { await goToPoint([p.coords.longitude, p.coords.latitude], 'your location'); } finally { busy = false; } },
			() => { busy = false; msg = 'We couldn’t get your location. Type an address instead.'; },
			{ timeout: 10000 }
		);
	}

	function keys(e: KeyboardEvent) {
		if (!open || !hits.length) return;
		if (e.key === 'ArrowDown') { e.preventDefault(); active = (active + 1) % hits.length; }
		else if (e.key === 'ArrowUp') { e.preventDefault(); active = (active - 1 + hits.length) % hits.length; }
		else if (e.key === 'Escape') { open = false; active = -1; }
	}
</script>

<svelte:document onclick={(e) => {
	// A clicked suggestion can be removed from the page before this runs (picking "Look up in …").
	const t = e.target as Element;
	if (t.isConnected && !t.closest('.search')) open = false;
}} />

<div class="wrap {variant}">
	<form class="search" onsubmit={submit} autocomplete="off" role="search">
		<div class="field">
			<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><circle cx="11" cy="11" r="7" /><path d="M16.5 16.5L21 21" /></svg>
			<input
				type="search" bind:value={q}
				placeholder={variant === 'hero' ? 'Enter your street address or ZIP code' : 'Address, ZIP, county or utility'}
				aria-label="Search by street address, ZIP code, county or utility name"
				role="combobox" aria-expanded={open && hits.length > 0} aria-controls={listId} aria-autocomplete="list"
				aria-activedescendant={active >= 0 ? `${listId}-${active}` : undefined}
				oninput={() => { msg = ''; open = true; active = -1; needSystems(); if (/^\d{3}/.test(q.trim())) needZips(); }}
				onfocus={() => { open = true; }} onkeydown={keys}
			/>
			{#if open && hits.length}
				<ul class="suggest" id={listId} role="listbox">
					{#each hits as h, i (h.href + (h.zip ?? '') + (h.lookIn ?? '') + h.label)}
						<li id="{listId}-{i}" role="option" aria-selected={i === active} class:on={i === active}>
							<a href={h.href} tabindex="-1" onclick={(e) => { e.preventDefault(); go(h); }}>{h.label}<span>{h.sub}</span></a>
						</li>
					{/each}
				</ul>
			{/if}
		</div>
		<button type="submit" class="primary" disabled={busy}>{variant === 'hero' ? 'Check my water' : 'Search'}</button>
		{#if variant === 'compact'}
			<button type="button" class="icon" onclick={locateMe} disabled={busy} title="Use my location" aria-label="Use my location">
				<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><circle cx="12" cy="12" r="3.2" /><circle cx="12" cy="12" r="8" class="ring" /><path d="M12 1.5v3M12 19.5v3M1.5 12h3M19.5 12h3" /></svg>
			</button>
		{/if}
	</form>
	{#if variant === 'hero'}
		<p class="alt">
			<button type="button" class="linkish" onclick={locateMe} disabled={busy}>Use my current location</button>
			<span>·</span> or type a ZIP or postcode, county or utility name
		</p>
	{/if}
	{#if msg}<p class="msg" role="status">{msg}</p>{/if}
</div>

<style>
	.search { display: flex; gap: 8px; }
	.field { position: relative; flex: 1; min-width: 0; }
	.field > svg { position: absolute; left: 12px; top: 50%; transform: translateY(-50%); fill: none; stroke: var(--muted); stroke-width: 2; stroke-linecap: round; pointer-events: none; }
	input { width: 100%; padding: 9px 12px 9px 38px; border: 1px solid var(--border-strong); border-radius: 10px; font: inherit; background: #fff; color: var(--ink); }
	input:focus { outline: 2px solid var(--accent); outline-offset: 1px; border-color: var(--accent); }
	.primary { background: var(--accent); border-color: var(--accent); color: #fff; font-weight: 600; border-radius: 10px; white-space: nowrap; }
	.primary:hover { background: var(--accent-ink); }
	.icon { border-radius: 10px; padding: 8px 10px; display: grid; place-items: center; }
	.icon svg { fill: var(--ink); stroke: var(--ink); stroke-width: 1.8; stroke-linecap: round; }
	.icon .ring { fill: none; }
	button:disabled { opacity: 0.6; cursor: progress; }
	.suggest { position: absolute; top: calc(100% + 4px); left: 0; right: 0; z-index: 30; margin: 0; padding: 4px; list-style: none; background: #fff; border: 1px solid var(--line); border-radius: 10px; box-shadow: var(--shadow-lg); max-height: 360px; overflow: auto; text-align: left; }
	.suggest a { display: block; padding: 8px 10px; border-radius: 6px; color: var(--ink); text-decoration: none; }
	.suggest li.on a, .suggest a:hover { background: var(--tint); }
	.suggest span { display: block; font-size: 12.5px; color: var(--muted); }
	.msg { color: var(--muted); font-size: 13.5px; margin: 8px 0 0; }

	.hero .search { gap: 10px; }
	.hero input { padding: 16px 16px 16px 46px; font-size: 18px; border-radius: 14px; box-shadow: var(--shadow); }
	.hero .field > svg { left: 16px; width: 22px; height: 22px; }
	.hero .primary { padding: 0 22px; font-size: 17px; border-radius: 14px; box-shadow: var(--shadow); }
	.hero .alt { margin: 12px 0 0; font-size: 14px; color: var(--muted); display: flex; gap: 8px; justify-content: center; flex-wrap: wrap; }
	.hero .msg { text-align: center; font-size: 15px; color: var(--ink); }
	@media (max-width: 560px) {
		.hero .search { flex-direction: column; }
		.hero .primary { padding: 14px; }
	}
	.compact { width: 100%; }
	.compact .msg { position: absolute; background: #fff; border: 1px solid var(--line); border-radius: 8px; padding: 8px 10px; box-shadow: var(--shadow-lg); z-index: 30; max-width: 340px; }
</style>
