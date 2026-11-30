import { error } from '@sveltejs/kit';
import { getJson } from '$lib/data';
import type { NzMeta, NzRegion } from '$lib/intl/nz';

export const prerender = 'auto';

export async function load({ fetch, params }) {
	if (!/^[a-z-]{3,30}$/.test(params.slug)) error(404, 'No such region');
	const [region, nz] = await Promise.all([
		getJson<NzRegion>(fetch, `intl/nz/region/${params.slug}.json`, 'region'),
		getJson<NzMeta>(fetch, 'intl/nz/meta.json')
	]);
	return { region, nz };
}
