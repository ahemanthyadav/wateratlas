// The one list of countries the site knows (docs/INTERNATIONAL.md). The header menu,
// footer, /international, /data and the map's country switch all read it. A country
// appears once `on` is true; its pipeline must have exported site/static/v1/intl/<cc>/.

export type Continent = 'Americas' | 'Europe' | 'Asia' | 'Oceania';

export interface Country {
	cc: string;
	name: string;
	continent: Continent;
	/** One sentence for cards: what the section is. */
	what: string;
	bounds: [number, number, number, number];
	/** How the main map draws it: the four first-wave countries have their own code in
	 *  Map.svelte; the rest use the shared map-file contract. */
	map: 'custom' | { file: string; kind: 'fill' | 'circle'; tiles?: boolean };
	/** One sentence for the /map side panel: what a colour or dot stands for. */
	mapNote?: string;
	/** Postcode format, copied from that country's postcodes.json so the main search box
	 *  can tell which countries a typed code could belong to before downloading anything. */
	postcode?: { pattern: string; prefix?: number; lengths?: number[]; name: string };
	on: boolean;
}

export const COUNTRIES: Country[] = [
	{ cc: 'fr', name: 'France', continent: 'Europe', on: true, postcode: { pattern: '^\\d{5}$', name: 'code postal' }, map: 'custom', bounds: [-5.2, 41.3, 9.6, 51.1],
		what: 'A report for every supply zone and commune, from every official tap-water sample.' },
	{ cc: 'ie', name: 'Ireland', continent: 'Europe', on: true, map: 'custom', bounds: [-10.7, 51.4, -5.9, 55.4],
		what: 'A report for every public supply zone, from EPA test results and the list of supplies needing corrective action.' },
	{ cc: 'dk', name: 'Denmark', continent: 'Europe', on: true, postcode: { pattern: '^\\d{4}$', name: 'postnummer' }, map: 'custom', bounds: [8, 54.5, 15.2, 57.8],
		what: 'A report for every waterworks, from the national drinking-water database.' },
	{ cc: 'in', name: 'India', continent: 'Asia', on: true, postcode: { pattern: '^[1-9]\\d{5}$', name: 'PIN code' }, map: 'custom', bounds: [68, 6.5, 97.5, 37.2],
		what: 'A district map of groundwater quality. Context only, not a report on anyone’s tap water.' },

	// Second wave (2026-11-27). Switched on as each section lands.
	{ cc: 'tw', name: 'Taiwan', continent: 'Asia', on: true, postcode: { pattern: '^\\d{3}$', prefix: 3, lengths: [3, 6], name: 'postal code' }, bounds: [118.1, 21.8, 122.1, 26.4],
		map: { file: 'intl/tw/map.geojson', kind: 'fill' },
		what: 'Official tap-water samples by township (2023 to Feb 2026), with lead.' },
	{ cc: 'kr', name: 'South Korea', continent: 'Asia', on: true, postcode: { pattern: '^\\d{5}$', name: 'postcode' }, bounds: [125.8, 33.0, 129.7, 38.7],
		map: { file: 'intl/kr/map.geojson', kind: 'fill' },
		mapNote: 'Each city or county is coloured by the treatment plants in it. Results are measured where water leaves the plant, not at the tap, and almost every plant met every limit in 2025.',
		what: 'Monthly legal tests at 437 water treatment plants, by city and county (plant outlet, not the tap).' },
	{ cc: 'ca', name: 'Canada (Ontario)', continent: 'Americas', on: true, postcode: { pattern: '^[KLMNP]\\d[A-Z]$', prefix: 3, name: 'postal code' }, bounds: [-95.2, 41.6, -74.3, 56.9],
		map: { file: 'intl/ca/map.geojson', kind: 'fill' },
		what: 'Every test result for Ontario’s drinking-water systems, with orders and convictions.' },
	{ cc: 'br', name: 'Brazil', continent: 'Americas', on: true, bounds: [-74, -34, -34.8, 5.3],
		map: { file: 'intl/br/map.pmtiles', kind: 'fill', tiles: true },
		what: 'National drinking-water surveillance results for every water system and município.' },
	{ cc: 'cl', name: 'Chile', continent: 'Americas', on: true, bounds: [-75.7, -55.9, -66.4, -17.5],
		map: { file: 'intl/cl/map.geojson', kind: 'fill' },
		what: 'Monthly compliance of every urban water service, from the sanitation regulator.' },
	{ cc: 'uy', name: 'Uruguay', continent: 'Americas', on: true, bounds: [-58.5, -35, -53, -30],
		map: { file: 'intl/uy/map.geojson', kind: 'circle' },
		what: 'Bacteria and appearance tests by town from the national utility.' },
	{ cc: 'es', name: 'Spain', continent: 'Europe', on: true, postcode: { pattern: '^\\d{5}$', name: 'código postal' }, bounds: [-18.2, 27.6, 4.4, 43.9],
		map: { file: 'intl/es/map.pmtiles', kind: 'fill', tiles: true },
		what: 'Every sample in the national drinking-water information system, by distribution network.' },
	{ cc: 'ee', name: 'Estonia', continent: 'Europe', on: true, postcode: { pattern: '^\\d{5}$', name: 'sihtnumber' }, bounds: [21.7, 57.5, 28.3, 59.8],
		map: { file: 'intl/ee/map.geojson', kind: 'circle' },
		mapNote: 'Each dot is a water system, coloured by its status. Many are placed at the centre of a village they serve, so a dot’s position is approximate. Estonia’s data is share-alike (CC BY-SA 3.0).',
		what: 'Health Board test results for every water system, with lead and PFAS.' },
	{ cc: 'si', name: 'Slovenia', continent: 'Europe', on: true, postcode: { pattern: '^\\d{4}$', name: 'poštna številka' }, bounds: [13.3, 45.4, 16.7, 46.9],
		map: { file: 'intl/si/map.geojson', kind: 'circle' },
		what: 'National monitoring results for every supply zone, with lead and PFAS.' },
	{ cc: 'nz', name: 'New Zealand', continent: 'Oceania', on: true, bounds: [166, -47.4, 178.7, -34.3],
		map: { file: 'intl/nz/map.geojson', kind: 'fill' },
		mapNote: 'Each region is coloured by its registered supplies: dark red when all of them need attention, light red when only some do. The status rests on the regulator’s compliance records and notices for 2025, not on test results; outlines include coastal water.',
		what: 'The water regulator’s compliance records and advisories for every registered supply.' }
];

export const live = (): Country[] => COUNTRIES.filter((c) => c.on);
export const byCode = (cc: string): Country | undefined => COUNTRIES.find((c) => c.cc === cc);
export const CONTINENTS: Continent[] = ['Americas', 'Europe', 'Asia', 'Oceania'];
/** Matches a path inside a country section, e.g. /fr/zone/123 -> 'fr'. */
export const countryOf = (path: string): string | null => {
	const cc = path.split('/')[1];
	return cc && live().some((c) => c.cc === cc) ? cc : null;
};
