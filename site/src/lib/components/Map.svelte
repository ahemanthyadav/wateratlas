<script lang="ts">
	import { onMount } from 'svelte';
	import { goto } from '$app/navigation';
	import type { Map as MlMap, Marker, ExpressionSpecification } from 'maplibre-gl';
	import 'maplibre-gl/dist/maplibre-gl.css';
	import { dataUrl } from '$lib/data';
	import { featureBBox } from '$lib/geo';
	import { areasAt, loadCounties } from '$lib/lookup';
	import { LAYERS, NODATA, type Layer } from '$lib/layers';
	import type { County } from '$lib/types';
	import { ui } from '$lib/ui.svelte';
	import { STATUS_SHORT, type Tone } from '$lib/status';
	import { REGIONS, frExpr, ieExpr, inExpr, statusExpr, zonesExpr, type Region } from '$lib/intl/regions';
	import { byCode } from '$lib/intl/countries';

	let el: HTMLDivElement;
	let map = $state.raw<MlMap | null>(null);
	let ready = $state(false);
	let marker: Marker | null = null;
	let selected: string | null = null;
	let hovered: number | null = null;
	let ensureNow: (r: Region) => void = () => {};

	const layer = $derived(LAYERS.find((l) => l.id === ui.layerId) ?? LAYERS[0]);
	const regionBounds = (r: Region) => REGIONS.find((x) => x.id === r)!.bounds;

	// Countries outside the US (docs/INTERNATIONAL.md): added the first time the map
	// shows them, so a US visitor never downloads them.
	const loaded = new Set<Region>();
	type Props = Record<string, string | number | boolean | undefined>;
	const plural = (n: number, w: string) => `${n} ${w}${n === 1 ? '' : 's'}`;
	let tipRef: import('maplibre-gl').Popup | null = null;
	const INTL: Record<string, {
		layer: string; tip: (p: Props) => [string, string]; href: (p: Props) => string | null;
	}> = {
		fr: {
			layer: 'fr-fill',
			tip: (p) => [String(p.name), !p.zones ? 'No supply zone listed for this commune'
				: p.status === 'act_some' ? `${p.zones_act} of ${p.zones} supply zones need attention`
				: +p.zones === 1 ? `1 supply zone: ${STATUS_SHORT[p.status as Tone]}`
				: `${p.zones} supply zones; most serious status: ${STATUS_SHORT[p.status as Tone]}`],
			href: (p) => (p.zones ? `/fr/commune/${p.code}` : null)
		},
		ie: {
			layer: 'ie-fill',
			tip: (p) => [String(p.name), p.act_pct != null
				? `${p.act_pct}% of people on public supplies are in a zone that needs attention (${p.zones_act ?? 0} of ${p.zones} zones)`
				: 'No public supply zones'],
			href: (p) => `/ie/county/${p.id}`
		},
		dk: {
			layer: 'dk-pt',
			tip: (p) => [`${p.name}, ${p.muni}`, STATUS_SHORT[p.status as Tone]],
			href: (p) => `/dk/waterworks/${p.id}`
		},
		in: {
			layer: 'in-fill',
			tip: (p) => {
				const k = ui.inKey;
				const n = p[`${k}_n`] as number | undefined;
				return [`${p.name}, ${p.st}`, n == null ? 'No monitoring well tested for this'
					: `${p[`${k}_over`] ?? 0} of ${plural(n, 'monitoring well')} above the IS 10500 limit (groundwater, not tap water)`];
			},
			href: (p) => (p.page ? `/in/district/${p.code}` : null)
		}
	};

	function ensure(m: MlMap, cc: Region, before: string | undefined) {
		if (cc === 'us' || loaded.has(cc)) return;
		loaded.add(cc);
		const line = { 'line-color': '#ffffff', 'line-width': ['interpolate', ['linear'], ['zoom'], 4, 0.15, 9, 0.9] } as const;
		if (cc === 'fr') {
			m.addSource('fr', {
				type: 'vector', url: 'pmtiles://' + new URL(dataUrl('intl/fr/communes.pmtiles'), location.href).href,
				attribution: 'France: Ministère de la Santé, IGN/Etalab (Licence Ouverte)'
			});
			m.addLayer({ id: 'fr-fill', type: 'fill', source: 'fr', 'source-layer': 'communes',
				paint: { 'fill-color': frExpr(), 'fill-opacity': 0.75 } }, before);
			m.addLayer({ id: 'fr-line', type: 'line', source: 'fr', 'source-layer': 'communes', minzoom: 7,
				paint: line as never }, before);
		} else if (cc === 'ie') {
			m.addSource('ie', { type: 'geojson', data: dataUrl('intl/ie/map.geojson'),
				attribution: 'Ireland: EPA, Uisce Éireann, © Tailte Éireann (CC BY 4.0)' });
			m.addLayer({ id: 'ie-fill', type: 'fill', source: 'ie', paint: { 'fill-color': ieExpr(), 'fill-opacity': 0.8 } }, before);
			m.addLayer({ id: 'ie-line', type: 'line', source: 'ie', paint: { 'line-color': '#55626a', 'line-width': 0.8 } }, before);
		} else if (cc === 'dk') {
			m.addSource('dk', { type: 'geojson', data: dataUrl('intl/dk/map.geojson'),
				attribution: 'Denmark: GEUS Jupiter (CC BY 4.0)' });
			m.addLayer({ id: 'dk-pt', type: 'circle', source: 'dk',
				// Problems on top, so they are not hidden under the many 'no concerns' dots.
				layout: { 'circle-sort-key': ['match', ['get', 'status'], 'act', 3, 'watch', 2, 'unknown', 1, 0] },
				paint: {
					'circle-color': statusExpr(), 'circle-stroke-color': '#ffffff', 'circle-stroke-width': 0.8,
					'circle-radius': ['interpolate', ['linear'], ['zoom'], 5, 2.5, 9, 5, 12, 8]
				} } as never, before);
		} else if (cc === 'in') {
			// Survey of India outlines; the basemap's national borders are hidden so the map
			// shows India's boundaries as India's survey draws them.
			for (const id of ['boundary_2', 'boundary_disputed']) if (m.getLayer(id)) m.setLayoutProperty(id, 'visibility', 'none');
			m.addSource('in', { type: 'geojson', data: dataUrl('intl/in/districts.geojson'),
				attribution: 'India: CGWB; boundaries Survey of India via NWIC' });
			m.addSource('in-states', { type: 'geojson', data: dataUrl('intl/in/states.geojson') });
			m.addLayer({ id: 'in-fill', type: 'fill', source: 'in', paint: { 'fill-color': inExpr(ui.inKey), 'fill-opacity': 0.85 } }, before);
			m.addLayer({ id: 'in-line', type: 'line', source: 'in', paint: line as never }, before);
			m.addLayer({ id: 'in-state', type: 'line', source: 'in-states',
				paint: { 'line-color': '#55626a', 'line-width': ['interpolate', ['linear'], ['zoom'], 3, 0.6, 7, 1.4] } }, before);
		} else {
			// Second wave: one map file per country, features carry id/name/status/href (docs/INTERNATIONAL.md).
			const c = byCode(cc);
			if (!c || c.map === 'custom') return;
			const src = `${cc}-src`, id = `${cc}-map`;
			const url = new URL(dataUrl(c.map.file), location.href).href;
			if (c.map.tiles) m.addSource(src, { type: 'vector', url: 'pmtiles://' + url, attribution: `${c.name}: see the ${c.name} section for sources` });
			else m.addSource(src, { type: 'geojson', data: url, attribution: `${c.name}: see the ${c.name} section for sources` });
			const sl = c.map.tiles ? { 'source-layer': 'map' } : {};
			if (c.map.kind === 'fill') {
				m.addLayer({ id, type: 'fill', source: src, ...sl, paint: { 'fill-color': zonesExpr(), 'fill-opacity': 0.75 } } as never, before);
				m.addLayer({ id: `${cc}-line`, type: 'line', source: src, ...sl, minzoom: 6, paint: line as never } as never, before);
			} else {
				m.addLayer({ id, type: 'circle', source: src, ...sl,
					layout: { 'circle-sort-key': ['match', ['get', 'status'], 'act', 3, 'watch', 2, 'unknown', 1, 0] },
					paint: { 'circle-color': statusExpr(), 'circle-stroke-color': '#ffffff', 'circle-stroke-width': 0.8,
						'circle-radius': ['interpolate', ['linear'], ['zoom'], 4, 2.5, 9, 5, 12, 8] } } as never, before);
			}
			bind(m, id, (p) => {
				const st = p.status === 'act' && p.zones_act != null && +p.zones_act < +(p.zones ?? 0)
					? `${p.zones_act} of ${p.zones} supplies need attention` : STATUS_SHORT[(p.status as Tone) ?? 'unknown'];
				return [String(p.name) + (p.sub ? `, ${p.sub}` : ''), st];
			}, (p) => (p.href ? String(p.href) : null));
		}
	}

	function bind(m: MlMap, layer: string, tipFn: (p: Props) => [string, string], href: (p: Props) => string | null) {
		m.on('mousemove', layer, (e) => {
			const p = e.features?.[0]?.properties as Props | undefined;
			if (!p || !tipRef) return;
			const [head, text] = tipFn(p);
			m.getCanvas().style.cursor = href(p) ? 'pointer' : '';
			const box = document.createElement('div');
			const b = document.createElement('b');
			b.textContent = head;
			box.append(b, document.createElement('br'), text);
			tipRef.setLngLat(e.lngLat).setDOMContent(box).addTo(m);
		});
		m.on('mouseleave', layer, () => {
			tipRef?.remove();
			m.getCanvas().style.cursor = '';
		});
		m.on('click', layer, (e) => {
			const p = e.features?.[0]?.properties as Props | undefined;
			const h = p && href(p);
			if (h) goto(h);
		});
	}

	function fillExpr(l: Layer): ExpressionSpecification {
		const step: unknown[] = ['step', ['get', l.id], l.colors[0]];
		l.stops.forEach((s, i) => step.push(s, l.colors[i + 1]));
		return ['case', ['has', l.id], step, NODATA] as unknown as ExpressionSpecification;
	}

	const BLANK = {
		version: 8 as const, sources: {},
		layers: [{ id: 'bg', type: 'background' as const, paint: { 'background-color': '#eef1f2' } }]
	};

	onMount(() => {
		let dead = false;
		(async () => {
			const [{ default: maplibregl }, { Protocol }, counties] = await Promise.all([
				import('maplibre-gl'),
				import('pmtiles'),
				loadCounties()
			]);
			if (dead) return;
			ui.counties = counties;
			maplibregl.addProtocol('pmtiles', new Protocol().tile);

			// Street basemap from OpenFreeMap; fall back to a plain background if it is unreachable.
			let style: string | typeof BLANK = 'https://tiles.openfreemap.org/styles/positron';
			try {
				const r = await fetch(style);
				if (!r.ok) throw new Error();
			} catch {
				style = BLANK;
			}
			if (dead) return;

			const m = new maplibregl.Map({
				container: el, style, bounds: [-125, 24, -66.5, 50], fitBoundsOptions: { padding: 20 },
				minZoom: 2, maxZoom: 15, attributionControl: { compact: true }
			});
			m.addControl(new maplibregl.NavigationControl({ showCompass: false }), 'top-right');
			const tip = new maplibregl.Popup({ closeButton: false, closeOnClick: false, offset: 10 });
			tipRef = tip;

			m.on('load', () => {
				const firstLabel = m.getStyle().layers.find((l) => l.type === 'symbol')?.id;
				m.addSource('counties', { type: 'geojson', data: counties });
				m.addSource('states', { type: 'geojson', data: dataUrl('states.geojson') });
				m.addSource('areas', {
					type: 'vector',
					url: 'pmtiles://' + new URL(dataUrl('tiles/areas.pmtiles'), location.href).href
				});
				m.addLayer({
					id: 'county-fill', type: 'fill', source: 'counties',
					paint: {
						'fill-color': fillExpr(layer),
						'fill-opacity': ['case', ['boolean', ['feature-state', 'sel'], false], 0.1, 0.8]
					}
				}, firstLabel);
				m.addLayer({
					id: 'county-line', type: 'line', source: 'counties',
					paint: { 'line-color': '#ffffff', 'line-width': ['interpolate', ['linear'], ['zoom'], 3, 0.15, 7, 0.8] }
				}, firstLabel);
				m.addLayer({
					id: 'state-line', type: 'line', source: 'states',
					paint: { 'line-color': '#55626a', 'line-width': ['interpolate', ['linear'], ['zoom'], 3, 0.6, 7, 1.4] }
				}, firstLabel);
				// Service areas: faint everywhere once zoomed in, strong for the ones in focus.
				m.addLayer({
					id: 'area-fill', type: 'fill', source: 'areas', 'source-layer': 'areas', minzoom: 7,
					paint: { 'fill-color': '#0b5c7a', 'fill-opacity': 0.1 }
				}, firstLabel);
				m.addLayer({
					id: 'area-line', type: 'line', source: 'areas', 'source-layer': 'areas', minzoom: 7,
					paint: { 'line-color': '#0b5c7a', 'line-width': 0.7, 'line-opacity': 0.7 }
				}, firstLabel);
				m.addLayer({
					id: 'area-hl-fill', type: 'fill', source: 'areas', 'source-layer': 'areas',
					filter: ['in', ['get', 'pwsid'], ['literal', []]],
					paint: { 'fill-color': '#0a6a8c', 'fill-opacity': 0.16 }
				}, firstLabel);
				m.addLayer({
					id: 'area-hl-line', type: 'line', source: 'areas', 'source-layer': 'areas',
					filter: ['in', ['get', 'pwsid'], ['literal', []]],
					paint: { 'line-color': '#074d66', 'line-width': 2.6 }
				}, firstLabel);
				m.addLayer({
					id: 'county-outline', type: 'line', source: 'counties',
					paint: {
						'line-color': '#1c2a33',
						'line-width': ['case', ['boolean', ['feature-state', 'sel'], false], 2.5,
							['boolean', ['feature-state', 'hover'], false], 1.5, 0]
					}
				});
				// Load another country's layer once the view reaches it.
				const inView = () => {
					if (m.getZoom() < 3) return;
					const b = m.getBounds();
					for (const r of REGIONS) {
						const [w, so, e, n] = r.bounds;
						if (b.getWest() < e && b.getEast() > w && b.getSouth() < n && b.getNorth() > so) ensure(m, r.id, firstLabel);
					}
				};
				m.on('moveend', inView);
				for (const cfg of Object.values(INTL)) bind(m, cfg.layer, cfg.tip, cfg.href);
				ensureNow = (r) => ensure(m, r, firstLabel);
				map = m;
				ready = true;
				inView();
			});

			m.on('mousemove', 'county-fill', (e) => {
				const f = e.features?.[0];
				if (!f) return;
				if (hovered !== f.id) {
					if (hovered != null) m.setFeatureState({ source: 'counties', id: hovered }, { hover: false });
					hovered = f.id as number;
					m.setFeatureState({ source: 'counties', id: hovered }, { hover: true });
				}
				const c = f.properties as County;
				if (c.fips === ui.fips) {
					tip.remove();
					m.getCanvas().style.cursor = 'crosshair';
					return;
				}
				m.getCanvas().style.cursor = 'pointer';
				const has = c[layer.id] != null || layer.id === 'pfas_over_pop_pct';
				const box = document.createElement('div');
				const b = document.createElement('b');
				b.textContent = `${c.full_name}, ${c.state}`;
				box.append(b, document.createElement('br'), has ? layer.tip(c) : 'No data');
				tip.setLngLat(e.lngLat).setDOMContent(box).addTo(m);
			});
			m.on('mouseleave', 'county-fill', () => {
				if (hovered != null) m.setFeatureState({ source: 'counties', id: hovered }, { hover: false });
				hovered = null;
				tip.remove();
				m.getCanvas().style.cursor = '';
			});
			m.on('click', 'county-fill', (e) => {
				const fips = (e.features?.[0]?.properties as County | undefined)?.fips;
				if (!fips) return;
				if (fips === ui.fips && !ui.pwsid) {
					// Second click inside the open county: which utility covers this spot?
					const pt: [number, number] = [e.lngLat.lng, e.lngLat.lat];
					areasAt(pt).catch(() => []).then((systems) => {
						ui.spot = { pt, label: 'the spot you clicked', fips, systems };
					});
				} else {
					goto(`/county/${fips}`);
				}
			});
		})();
		return () => {
			dead = true;
			map?.remove();
		};
	});

	// India: which substance colours the districts.
	$effect(() => {
		const k = ui.inKey;
		if (ready && map?.getLayer('in-fill')) map.setPaintProperty('in-fill', 'fill-color', inExpr(k));
	});

	// Colour layer.
	$effect(() => {
		if (ready && map) map.setPaintProperty('county-fill', 'fill-color', fillExpr(layer));
	});

	// With a county or utility open, fade the national colours so the place in focus reads clearly.
	$effect(() => {
		const focused = !!(ui.fips || ui.pwsid);
		if (!ready || !map) return;
		map.setPaintProperty('county-fill', 'fill-opacity',
			['case', ['boolean', ['feature-state', 'sel'], false], 0.06, focused ? 0.22 : 0.8]);
	});

	// Selected county outline.
	$effect(() => {
		const fips = ui.fips;
		if (!ready || !map) return;
		if (selected) map.setFeatureState({ source: 'counties', id: +selected }, { sel: false });
		if (fips) map.setFeatureState({ source: 'counties', id: +fips }, { sel: true });
		selected = fips;
	});

	// Camera: utility extent, else the chosen spot, else the county, else the country.
	$effect(() => {
		const { fips, bbox, spot, pwsid, region } = ui;
		if (!ready || !map) return;
		if (pwsid && bbox) {
			// With a pin inside the utility's area, stay close to the pin rather than the whole area.
			if (spot) map.flyTo({ center: spot.pt, zoom: 11, duration: 700 });
			else map.fitBounds([[bbox[0], bbox[1]], [bbox[2], bbox[3]]], { padding: 60, maxZoom: 12, duration: 700 });
		} else if (spot) {
			if (map.getZoom() < 10 || !map.getBounds().contains(spot.pt)) map.flyTo({ center: spot.pt, zoom: 12, duration: 900 });
		} else if (fips && ui.counties) {
			const f = ui.counties.features.find((x) => x.properties?.fips === fips);
			if (f) {
				const b = featureBBox(f);
				map.fitBounds([[b[0], b[1]], [b[2], b[3]]], { padding: 50, maxZoom: 10, duration: 700 });
			}
		} else if (!pwsid) {
			ensureNow(region);
			const b = regionBounds(region);
			map.fitBounds([[b[0], b[1]], [b[2], b[3]]], { padding: 20, duration: 700 });
		}
	});

	// Marker on the chosen spot.
	$effect(() => {
		const spot = ui.spot;
		if (!ready || !map) return;
		marker?.remove();
		marker = null;
		if (spot) {
			import('maplibre-gl').then(({ default: maplibregl }) => {
				if (ui.spot === spot && map) marker = new maplibregl.Marker({ color: '#b3341f' }).setLngLat(spot.pt).addTo(map);
			});
		}
	});

	// Emphasised service areas.
	$effect(() => {
		const ids = [...new Set([ui.pwsid, ...(ui.spot?.systems ?? []), ...ui.emphasis].filter(Boolean))] as string[];
		if (!ready || !map) return;
		const filter = ['in', ['get', 'pwsid'], ['literal', ids]] as unknown as ExpressionSpecification;
		map.setFilter('area-hl-fill', filter);
		map.setFilter('area-hl-line', filter);
	});
</script>

<div bind:this={el} class="map" role="application" aria-label="Map of drinking-water records: United States counties, and France, Ireland, Denmark and India. The same information is available as tables on each country's pages."></div>

<style>
	.map { width: 100%; height: 100%; }
	.map :global(.maplibregl-popup-content) { font: 13px/1.35 system-ui, sans-serif; padding: 8px 10px; }
</style>
