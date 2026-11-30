import { error } from '@sveltejs/kit';
import { getJson } from '$lib/data';
import type { KrArea, KrMeta } from '$lib/intl/kr';

// Every area is pre-rendered (static/v1/intl/kr/prerender.json).
export const prerender = 'auto';

export async function load({ fetch, params }) {
	if (!/^[a-z0-9-]{2,40}$/.test(params.id)) error(404, 'No such area');
	const [a, kr] = await Promise.all([
		getJson<KrArea>(fetch, `intl/kr/area/${params.id}.json`, 'area'),
		getJson<KrMeta>(fetch, 'intl/kr/meta.json', 'country')
	]);
	return { a, kr };
}
