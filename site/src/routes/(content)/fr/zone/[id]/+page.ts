import { error } from '@sveltejs/kit';
import { getJson } from '$lib/data';
import type { FrMeta, FrZone } from '$lib/intl/fr';

// Larger zones are pre-rendered (intl/fr/prerender.json); the rest are
// rendered in the browser from the same data file.
export const prerender = 'auto';

export async function load({ fetch, params }) {
	if (!/^[0-9A-Z]{9}$/.test(params.id)) error(404, 'No such supply zone');
	const [zone, fr] = await Promise.all([
		getJson<FrZone>(fetch, `intl/fr/zone/${params.id}.json`, 'supply zone'),
		getJson<FrMeta>(fetch, 'intl/fr/meta.json')
	]);
	return { zone, fr };
}
