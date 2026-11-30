// The main map's countries. The US layers are in layers.ts; this file describes how
// each other country is drawn (docs/INTERNATIONAL.md). Colours here are the map's only
// definition of them; legends on /map read the same values.
import type { ExpressionSpecification } from 'maplibre-gl';
import { NODATA } from '$lib/layers';
import { RAMP, STOPS } from '$lib/intl/in';

import { live } from '$lib/intl/countries';

/** 'us' or a country code from countries.ts. */
export type Region = string;

export const REGIONS: { id: Region; name: string; bounds: [number, number, number, number] }[] = [
	{ id: 'us', name: 'United States', bounds: [-125, 24, -66.5, 50] },
	...live().map((c) => ({ id: c.cc, name: c.name, bounds: c.bounds }))
];

/** Status colours on the map (fills and points). Fills are always shown with a legend
 *  that names each level; pages carry the shapes. */
export const STATUS_COLOR = { act: '#c0321f', watch: '#e8a317', ok: '#6fb18a', unknown: NODATA } as const;

/** France: a commune where only some of its supply zones need attention. */
export const SOME_ACT_COLOR = '#ef9f8f';

export const frExpr = (): ExpressionSpecification =>
	['match', ['get', 'status'],
		'act', STATUS_COLOR.act, 'act_some', SOME_ACT_COLOR, 'watch', STATUS_COLOR.watch, 'ok', STATUS_COLOR.ok,
		STATUS_COLOR.unknown] as unknown as ExpressionSpecification;

/** Second-wave map files: polygons that group several supplies carry zones/zones_act,
 *  and 'act' with only some zones affected is drawn light red, as for France. */
export const zonesExpr = (): ExpressionSpecification =>
	['case',
		['all', ['==', ['get', 'status'], 'act'], ['has', 'zones_act'], ['<', ['get', 'zones_act'], ['get', 'zones']]], SOME_ACT_COLOR,
		statusExpr()] as unknown as ExpressionSpecification;

export const statusExpr = (prop = 'status'): ExpressionSpecification =>
	['match', ['get', prop],
		'act', STATUS_COLOR.act, 'watch', STATUS_COLOR.watch, 'ok', STATUS_COLOR.ok,
		STATUS_COLOR.unknown] as unknown as ExpressionSpecification;

// Ireland: share of people on public supplies whose zone needs attention (same ramp as the US).
export const IE_RAMP = ['#eef3ee', '#fde3b8', '#f9b469', '#ea7a3a', '#b8351c'];
export const IE_STOPS = [0.0001, 5, 25, 50];
export const IE_LABELS = ['None', 'Up to 5%', '5 – 25%', '25 – 50%', 'More than 50%'];

export const ieExpr = (): ExpressionSpecification => {
	const step: unknown[] = ['step', ['get', 'act_pct'], IE_RAMP[0]];
	IE_STOPS.forEach((s, i) => step.push(s, IE_RAMP[i + 1]));
	return ['case', ['has', 'act_pct'], step, NODATA] as unknown as ExpressionSpecification;
};

// India: share of tested monitoring wells above the IS 10500 limit, for one substance.
export const IN_KEYS = [
	['fluoride', 'Fluoride'], ['nitrate', 'Nitrate'], ['uranium', 'Uranium'], ['tds', 'Salinity (TDS)']
] as const;
export type InKey = (typeof IN_KEYS)[number][0];

export const inExpr = (k: InKey): ExpressionSpecification => {
	const step: unknown[] = ['step', ['get', `${k}_pct`], RAMP[0]];
	STOPS.forEach((s, i) => step.push(s, RAMP[i + 1]));
	return ['case', ['has', `${k}_n`], step, NODATA] as unknown as ExpressionSpecification;
};
