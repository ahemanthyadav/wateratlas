import { error } from '@sveltejs/kit';
import { getJson } from '$lib/data';
import type { ClMeta, ClService } from '$lib/intl/cl';

// Every service area is listed in intl/cl/prerender.json; the same file also
// renders in the browser if a page is missing from the build.
export const prerender = 'auto';

export async function load({ fetch, params }) {
	if (!/^[a-z0-9-]{2,80}$/.test(params.id)) error(404, 'No such service area');
	const [service, cl] = await Promise.all([
		getJson<ClService>(fetch, `intl/cl/service/${params.id}.json`, 'service area'),
		getJson<ClMeta>(fetch, 'intl/cl/meta.json')
	]);
	return { service, cl };
}
