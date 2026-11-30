import type { County } from './types';
import { num, pct } from './format';

export interface Layer {
	id: keyof County;
	name: string;
	colors: string[];      // one more than stops
	stops: number[];
	labels: string[];
	nodata?: string;
	note: string;
	tip: (c: County) => string;
}

export const NODATA = '#d9dcd8';
// Single-hue-family light-to-dark ramp: readable without colour vision.
const CONCERN = ['#eef3ee', '#fde3b8', '#f9b469', '#ea7a3a', '#b8351c'];
const PCT_STOPS = [0.0001, 5, 25, 50];
const PCT_LABELS = ['None', 'Up to 5%', '5 – 25%', '25 – 50%', 'More than 50%'];

export const LAYERS: Layer[] = [
	{
		id: 'act_pop_pct', name: 'Needs attention now',
		colors: CONCERN, stops: PCT_STOPS, labels: PCT_LABELS,
		note: 'Share of people on community water whose utility has an unresolved health-based violation or a lead result above the action level.',
		tip: (c) => `${pct(c.act_pop_pct)} of people served · ${num(c.act_systems)} of ${num(c.n_cws)} systems need attention`
	},
	{
		id: 'mcl5_pop_pct', name: 'Over a legal limit in 5 years',
		colors: CONCERN, stops: PCT_STOPS, labels: PCT_LABELS,
		note: 'Share of people on community water whose utility exceeded a legal contaminant limit at least once in the last five years. One exceedance does not mean the water is unsafe today.',
		tip: (c) => `${pct(c.mcl5_pop_pct)} of people served · ${num(c.mcl5_systems)} of ${num(c.n_cws)} systems`
	},
	{
		id: 'hb5_pop_pct', name: 'Any health-based violation in 5 years',
		colors: CONCERN, stops: PCT_STOPS, labels: PCT_LABELS,
		note: 'Adds treatment failures (for example, not disinfecting properly or not fixing a known defect) to limit exceedances. Last five years.',
		tip: (c) => `${pct(c.hb5_pop_pct)} of people served · ${num(c.hb5_systems)} of ${num(c.n_cws)} systems`
	},
	{
		id: 'pfas_over_pop_pct', name: 'PFAS “forever chemicals”',
		colors: CONCERN, stops: PCT_STOPS, labels: PCT_LABELS, nodata: 'No systems tested',
		note: 'Share of people on tested systems where at least one sample had PFOA or PFOS above 4 parts per trillion (EPA’s 2024 limit). Testing covered systems serving 3,300 people or more and only a sample of smaller ones.',
		tip: (c) => c.pfas_tested_systems
			? `${num(c.pfas_over_systems)} of ${num(c.pfas_tested_systems)} tested systems above 4 ppt`
			: 'No systems tested'
	},
	{
		id: 'lead_over_pop_pct', name: 'Lead at the tap',
		colors: CONCERN, stops: PCT_STOPS, labels: PCT_LABELS,
		note: 'Share of people on systems whose latest lead result was above the federal action level (15 ppb at the 90th-percentile home). Lead comes from pipes and plumbing, so individual homes vary widely.',
		tip: (c) => `${num(c.lead_over_systems)} of ${num(c.lead_tested_systems)} tested systems above the action level`
	},
	{
		id: 'surface_pct', name: 'Where the water comes from',
		colors: ['#a6611a', '#dfc27d', '#eeeae0', '#80b9d8', '#1f6fa8'], stops: [20, 40, 60, 80],
		labels: ['Mostly groundwater (wells)', '', 'Mixed', '', 'Mostly rivers, lakes, reservoirs'],
		note: 'Share of people on community water whose utility relies mainly on surface water rather than wells.',
		tip: (c) => `${pct(c.surface_pct)} surface water · ${pct(100 - (c.surface_pct ?? 0))} groundwater`
	},
	{
		id: 'private_well_pct', name: 'Homes on private wells',
		colors: ['#f3f0f7', '#d4c9e6', '#a994cf', '#7a5cb0', '#4b2e83'], stops: [5, 15, 30, 50],
		labels: ['Under 5%', '5 – 15%', '15 – 30%', '30 – 50%', 'More than 50%'],
		note: 'Estimated share of residents who supply their own water, nearly all from private wells (USGS, 2015). Private wells are not regulated or tested by any agency.',
		tip: (c) => `${pct(c.private_well_pct)} of residents self-supplied (2015)`
	},
	{
		id: 'n_cws', name: 'Number of water systems',
		colors: ['#eef4f7', '#c3dbe6', '#8dbbd0', '#4a90b0', '#0b5c7a'], stops: [3, 10, 25, 60],
		labels: ['1 – 2', '3 – 9', '10 – 24', '25 – 59', '60 or more'],
		note: 'Community water systems serving each county. Many small systems usually means many small budgets.',
		tip: (c) => `${num(c.n_cws)} community systems · ${num(c.n_noncommunity)} other public systems`
	}
];
