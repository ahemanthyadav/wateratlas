import { error } from '@sveltejs/kit';
import { getJson } from '$lib/data';
import type { BrMeta, BrSystem } from '$lib/intl/br';

// The largest systems are pre-rendered (intl/br/prerender.json); the rest are
// rendered in the browser from the same data file.
export const prerender = 'auto';

export async function load({ fetch, params }) {
	if (!/^[SC][0-9]{12}$/.test(params.id)) error(404, 'No such water system');
	const [system, br] = await Promise.all([
		getJson<BrSystem>(fetch, `intl/br/system/${params.id}.json`, 'water system'),
		getJson<BrMeta>(fetch, 'intl/br/meta.json')
	]);
	return { system, br };
}
