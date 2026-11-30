import type { Feature, FeatureCollection, Geometry, Position } from 'geojson';

type Pt = [number, number];

function inRing(pt: Pt, ring: Position[]): boolean {
	let inside = false;
	for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
		const [xi, yi] = ring[i];
		const [xj, yj] = ring[j];
		if (yi > pt[1] !== yj > pt[1] && pt[0] < ((xj - xi) * (pt[1] - yi)) / (yj - yi) + xi) inside = !inside;
	}
	return inside;
}

export function inGeom(pt: Pt, g: Geometry): boolean {
	const polys = g.type === 'Polygon' ? [g.coordinates] : g.type === 'MultiPolygon' ? g.coordinates : [];
	return polys.some((poly) => inRing(pt, poly[0]) && !poly.slice(1).some((hole) => inRing(pt, hole)));
}

export type BBox = [number, number, number, number];

export function bboxOf(g: Geometry): BBox {
	const pts: Position[] = [];
	const walk = (c: unknown): void => {
		if (Array.isArray(c) && typeof c[0] === 'number') pts.push(c as Position);
		else if (Array.isArray(c)) c.forEach(walk);
	};
	walk((g as { coordinates: unknown }).coordinates);
	const box = (ps: Position[]): BBox => [
		Math.min(...ps.map((p) => p[0])), Math.min(...ps.map((p) => p[1])),
		Math.max(...ps.map((p) => p[0])), Math.max(...ps.map((p) => p[1]))
	];
	const b = box(pts);
	// The Aleutians cross the antimeridian; keep the western-hemisphere part.
	return b[2] - b[0] > 180 ? box(pts.filter((p) => p[0] < 0)) : b;
}

const boxes = new WeakMap<Feature, BBox>();
export function featureBBox(f: Feature): BBox {
	let b = boxes.get(f);
	if (!b) boxes.set(f, (b = bboxOf(f.geometry)));
	return b;
}

export function featureAt(fc: FeatureCollection, pt: Pt): Feature | undefined {
	return fc.features.find((f) => {
		const b = featureBBox(f);
		return pt[0] >= b[0] && pt[0] <= b[2] && pt[1] >= b[1] && pt[1] <= b[3] && inGeom(pt, f.geometry);
	});
}
