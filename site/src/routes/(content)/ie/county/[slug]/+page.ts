import { error } from '@sveltejs/kit';
import { getJson } from '$lib/data';
import type { IeLa, IeMeta } from '$lib/intl/ie';

export const prerender = 'auto';

export async function load({ fetch, params }) {
	if (!/^[a-z0-9-]+$/.test(params.slug)) error(404, 'No such local authority');
	const [ie, la] = await Promise.all([
		getJson<IeMeta>(fetch, 'intl/ie/meta.json'),
		getJson<IeLa>(fetch, `intl/ie/county/${params.slug}.json`, 'local authority')
	]);
	return { ie, la };
}
