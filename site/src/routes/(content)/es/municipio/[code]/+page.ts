import { error } from '@sveltejs/kit';
import { getJson } from '$lib/data';
import type { EsMeta, EsMuni } from '$lib/intl/es';

// The larger municipalities are pre-rendered (intl/es/prerender.json); the rest
// are rendered in the browser from the same data file.
export const prerender = 'auto';

export async function load({ fetch, params }) {
	if (!/^[0-9]{5}$/.test(params.code)) error(404, 'No such municipality');
	const [muni, es] = await Promise.all([
		getJson<EsMuni>(fetch, `intl/es/municipio/${params.code}.json`, 'municipality'),
		getJson<EsMeta>(fetch, 'intl/es/meta.json')
	]);
	return { muni, es };
}
