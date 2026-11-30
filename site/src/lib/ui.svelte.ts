// State shared between the map (which lives in the layout and survives page
// changes) and the pages beside it. Pages say what should be shown; the map
// reacts. A "spot" is a location the visitor picked - an address, their own
// position, or a click - together with the utilities found there.
import type { FeatureCollection } from 'geojson';
import type { InKey, Region } from '$lib/intl/regions';

export interface Spot {
	pt: [number, number];
	label: string;
	fips: string;
	/** Utilities whose mapped service area contains the point (for a ZIP, also those that
	 *  report serving it). */
	systems: string[];
	/** Set when the spot is the centre of a ZIP typed into the search box. */
	zip?: string;
}

class UI {
	layerId = $state('act_pop_pct');
	/** Which country the map page is showing (the map loads others as you pan). */
	region = $state<Region>('us');
	/** India layer: which substance colours the districts. */
	inKey = $state<InKey>('fluoride');
	/** Selected county (county page), or null. */
	fips = $state<string | null>(null);
	/** Utility whose page is open, and where to zoom for it. */
	pwsid = $state<string | null>(null);
	bbox = $state<[number, number, number, number] | null>(null);
	spot = $state<Spot | null>(null);
	/** Utilities to emphasise because their card is open in the list. */
	emphasis = $state<string[]>([]);
	/** County shapes with summary properties; set once they have loaded. */
	counties = $state.raw<FeatureCollection | null>(null);

	showHome(): void {
		this.fips = null; this.pwsid = null; this.bbox = null; this.spot = null; this.emphasis = [];
	}

	showCounty(fips: string): void {
		this.fips = fips; this.pwsid = null; this.bbox = null; this.emphasis = [];
		if (this.spot && this.spot.fips !== fips) this.spot = null;
	}

	showUtility(pwsid: string, bbox: [number, number, number, number] | undefined, fips: string | undefined): void {
		this.pwsid = pwsid; this.bbox = bbox ?? null; this.fips = fips ?? null; this.emphasis = [];
		// Keep the visitor's pin when this utility is the one found at it.
		if (this.spot && !this.spot.systems.includes(pwsid)) this.spot = null;
	}
}

export const ui = new UI();
