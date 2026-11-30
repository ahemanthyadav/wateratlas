import { error } from '@sveltejs/kit';
import { getJson } from '$lib/data';
import type { TwMeta, TwTownship } from '$lib/intl/tw';

// Every township is pre-rendered (intl/tw/prerender.json); the same data file
// also renders in the browser.
export const prerender = 'auto';

export async function load({ fetch, params }) {
	if (!/^\d{8}$/.test(params.id)) error(404, 'No such township');
	const [town, tw] = await Promise.all([
		getJson<TwTownship>(fetch, `intl/tw/township/${params.id}.json`, 'township'),
		getJson<TwMeta>(fetch, 'intl/tw/meta.json')
	]);
	return { town, tw };
}
