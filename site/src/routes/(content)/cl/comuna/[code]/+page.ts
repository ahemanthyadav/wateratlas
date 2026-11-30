import { error } from '@sveltejs/kit';
import { getJson } from '$lib/data';
import type { ClComuna, ClMeta } from '$lib/intl/cl';

export const prerender = 'auto';

export async function load({ fetch, params }) {
	if (!/^[0-9]{5}$/.test(params.code)) error(404, 'No such comuna');
	const [comuna, cl] = await Promise.all([
		getJson<ClComuna>(fetch, `intl/cl/comuna/${params.code}.json`, 'comuna'),
		getJson<ClMeta>(fetch, 'intl/cl/meta.json')
	]);
	return { comuna, cl };
}
