import { error } from '@sveltejs/kit';
import { getJson } from '$lib/data';
import type { UyMeta, UyTown } from '$lib/intl/uy';

// Every town is pre-rendered (static/v1/intl/uy/prerender.json); the same code
// renders in the browser.
export const prerender = 'auto';

export async function load({ fetch, params }) {
	if (!/^[a-z0-9-]{2,40}$/.test(params.id)) error(404, 'No such town');
	const [town, uy] = await Promise.all([
		getJson<UyTown>(fetch, `intl/uy/town/${params.id}.json`, 'town'),
		getJson<UyMeta>(fetch, 'intl/uy/meta.json', 'country')
	]);
	return { town, uy };
}
