<script lang="ts">
	// District choropleth for India. No street basemap on purpose: the district and state
	// outlines are Survey of India's, and a world basemap would draw India's borders
	// differently. Colours follow the US map's ramp; grey means no tested well.
	import { onMount } from 'svelte';
	import { goto } from '$app/navigation';
	import type { Map as MlMap, ExpressionSpecification } from 'maplibre-gl';
	import 'maplibre-gl/dist/maplibre-gl.css';
	import { dataUrl } from '$lib/data';
	import { NODATA, RAMP, STOPS, fmt, pctText, rejectLimit, type DistrictProps, type Limit, type ParamKey } from '$lib/intl/in';

	let { limits, key }: { limits: Limit[]; key: ParamKey } = $props();

	let el: HTMLDivElement;
	let map = $state.raw<MlMap | null>(null);
	let failed = $state(false);
	let hovered: number | null = null;

	const limit = $derived(limits.find((l) => l.key === key) ?? limits[0]);

	function fillExpr(k: ParamKey): ExpressionSpecification {
		const step: unknown[] = ['step', ['get', `${k}_pct`], RAMP[0]];
		STOPS.forEach((s, i) => step.push(s, RAMP[i + 1]));
		return ['case', ['has', `${k}_n`], step, NODATA] as unknown as ExpressionSpecification;
	}

	function tipText(p: DistrictProps, l: Limit): string {
		const n = p[`${l.key}_n`] as number | undefined;
		if (n == null) return l.map_year ? `No well tested for ${l.name.toLowerCase()} in ${l.map_year}` : 'Not in the published data';
		const over = (p[`${l.key}_over`] as number | undefined) ?? 0;
		return `${over} of ${n} ${n === 1 ? 'well' : 'wells'} above ${fmt(rejectLimit(l), l.key)} (${pctText((p[`${l.key}_pct`] as number) ?? 0)}), ${l.map_year}`;
	}

	onMount(() => {
		let dead = false;
		(async () => {
			const lib = await import('maplibre-gl').catch(() => null);
			if (!lib) {
				failed = true;
				return;
			}
			const maplibregl = lib.default;
			if (dead) return;
			const m = new maplibregl.Map({
				container: el,
				style: { version: 8, sources: {}, layers: [{ id: 'bg', type: 'background', paint: { 'background-color': '#eef1f2' } }] },
				bounds: [68, 6.5, 97.5, 37.2], fitBoundsOptions: { padding: 10 },
				minZoom: 3, maxZoom: 10, attributionControl: false, dragRotate: false
			});
			m.addControl(new maplibregl.NavigationControl({ showCompass: false }), 'top-right');
			m.addControl(new maplibregl.AttributionControl({
				compact: true, customAttribution: 'Boundaries: Survey of India via NWIC · Data: CGWB'
			}));
			const tip = new maplibregl.Popup({ closeButton: false, closeOnClick: false, offset: 10 });
			m.on('error', () => { /* a missing tile or file shows as an empty map, not a crash */ });
			m.on('load', () => {
				m.addSource('d', { type: 'geojson', data: dataUrl('intl/in/districts.geojson'), generateId: true });
				m.addSource('s', { type: 'geojson', data: dataUrl('intl/in/states.geojson') });
				m.addLayer({ id: 'd-fill', type: 'fill', source: 'd', paint: { 'fill-color': fillExpr(key), 'fill-opacity': 0.9 } });
				m.addLayer({ id: 'd-line', type: 'line', source: 'd', paint: { 'line-color': '#ffffff', 'line-width': ['interpolate', ['linear'], ['zoom'], 3, 0.2, 7, 1] } });
				m.addLayer({ id: 's-line', type: 'line', source: 's', paint: { 'line-color': '#55626a', 'line-width': ['interpolate', ['linear'], ['zoom'], 3, 0.6, 7, 1.6] } });
				m.addLayer({
					id: 'd-hover', type: 'line', source: 'd',
					paint: { 'line-color': '#1c2a33', 'line-width': ['case', ['boolean', ['feature-state', 'hover'], false], 2, 0] }
				});
				map = m;
			});
			m.on('mousemove', 'd-fill', (e) => {
				const f = e.features?.[0];
				if (!f) return;
				if (hovered !== f.id) {
					if (hovered != null) m.setFeatureState({ source: 'd', id: hovered }, { hover: false });
					hovered = f.id as number;
					m.setFeatureState({ source: 'd', id: hovered }, { hover: true });
				}
				const p = f.properties as DistrictProps;
				m.getCanvas().style.cursor = p.page ? 'pointer' : '';
				const box = document.createElement('div');
				const b = document.createElement('b');
				b.textContent = `${p.name}, ${p.st}`;
				box.append(b, document.createElement('br'), p.page ? tipText(p, limit) : 'No district code or monitoring data');
				tip.setLngLat(e.lngLat).setDOMContent(box).addTo(m);
			});
			m.on('mouseleave', 'd-fill', () => {
				if (hovered != null) m.setFeatureState({ source: 'd', id: hovered }, { hover: false });
				hovered = null;
				tip.remove();
				m.getCanvas().style.cursor = '';
			});
			m.on('click', 'd-fill', (e) => {
				const p = e.features?.[0]?.properties as DistrictProps | undefined;
				if (p?.page) goto(`/in/district/${p.code}`);
			});
		})();
		return () => {
			dead = true;
			map?.remove();
		};
	});

	$effect(() => {
		if (map) map.setPaintProperty('d-fill', 'fill-color', fillExpr(key));
	});
</script>

<div class="wrap">
	<div class="map" bind:this={el} role="img" aria-label="Map of India's districts coloured by the share of monitoring wells above the IS 10500 limit for {limit.name.toLowerCase()}. The same figures are listed by state below the map."></div>
	{#if failed}<p class="note">The map could not be loaded. Every district is listed below.</p>{/if}
</div>

<style>
	.wrap { position: relative; }
	.map { height: min(78vh, 640px); border-radius: var(--radius); overflow: hidden; border: 1px solid var(--line); background: #eef1f2; }
</style>
