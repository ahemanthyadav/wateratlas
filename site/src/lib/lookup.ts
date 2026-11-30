// "Which county and which utilities cover this point?" - answered in the
// browser from the published files, without needing the map on screen.
import type { FeatureCollection } from 'geojson';
import { dataUrl } from './data';
import { featureAt, inGeom } from './geo';

type Pt = [number, number];

let countiesPromise: Promise<FeatureCollection> | null = null;

/** County shapes with summary properties (2.8 MB); fetched once and shared with the map. */
export function loadCounties(): Promise<FeatureCollection> {
	countiesPromise ??= fetch(dataUrl('counties.geojson')).then((r) => r.json() as Promise<FeatureCollection>);
	return countiesPromise;
}

export async function countyAt(pt: Pt): Promise<string | undefined> {
	return featureAt(await loadCounties(), pt)?.properties?.fips as string | undefined;
}

const Z = 11; // the tiles' deepest zoom: service-area edges are accurate to a few metres here
let tiles: Promise<import('pmtiles').PMTiles> | null = null;

/** Utilities whose mapped service area contains the point. Reads one vector tile. */
export async function areasAt(pt: Pt): Promise<string[]> {
	tiles ??= import('pmtiles').then(
		({ PMTiles }) => new PMTiles(new URL(dataUrl('tiles/areas.pmtiles'), location.href).href)
	);
	const [{ VectorTile }, { PbfReader }, pm] = await Promise.all([
		import('@mapbox/vector-tile'), import('pbf'), tiles
	]);
	const n = 2 ** Z;
	const x = Math.floor(((pt[0] + 180) / 360) * n);
	const lat = (pt[1] * Math.PI) / 180;
	const y = Math.floor(((1 - Math.asinh(Math.tan(lat)) / Math.PI) / 2) * n);
	const tile = await pm.getZxy(Z, x, y);
	if (!tile) return [];
	const layer = new VectorTile(new PbfReader(new Uint8Array(tile.data))).layers.areas;
	const found = new Set<string>();
	for (let i = 0; layer && i < layer.length; i++) {
		const f = layer.feature(i);
		if (inGeom(pt, f.toGeoJSON(x, y, Z).geometry)) found.add(String(f.properties.pwsid));
	}
	return [...found];
}

export interface Located {
	fips?: string;
	systems: string[];
}

export async function locate(pt: Pt): Promise<Located> {
	const [fips, systems] = await Promise.all([countyAt(pt), areasAt(pt).catch(() => [])]);
	return { fips, systems };
}
