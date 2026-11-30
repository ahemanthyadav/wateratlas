import { error } from '@sveltejs/kit';
import { getJson } from '$lib/data';
import type { EeMeta, EeSystem } from '$lib/intl/ee';

// Every system is pre-rendered (intl/ee/prerender.json, about 1,000 pages); the
// browser can also render any of them from the same data file.
export const prerender = 'auto';

export async function load({ fetch, params }) {
	if (!/^[0-9]{1,7}$/.test(params.id)) error(404, 'No such water system');
	const [system, ee] = await Promise.all([
		getJson<EeSystem>(fetch, `intl/ee/system/${params.id}.json`, 'water system'),
		getJson<EeMeta>(fetch, 'intl/ee/meta.json')
	]);
	return { system, ee };
}
