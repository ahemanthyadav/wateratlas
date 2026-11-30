import { error } from '@sveltejs/kit';
import { getJson } from '$lib/data';
import type { EsMeta, EsNetwork } from '$lib/intl/es';

// Networks with the most samples are pre-rendered (intl/es/prerender.json); the
// rest are rendered in the browser from the same data file.
export const prerender = 'auto';

export async function load({ fetch, params }) {
	if (!/^[0-9]{5}-[0-9a-f]{6}$/.test(params.id)) error(404, 'No such distribution network');
	const [net, es] = await Promise.all([
		getJson<EsNetwork>(fetch, `intl/es/red/${params.id}.json`, 'distribution network'),
		getJson<EsMeta>(fetch, 'intl/es/meta.json')
	]);
	return { net, es };
}
