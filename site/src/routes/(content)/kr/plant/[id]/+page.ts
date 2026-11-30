import { error } from '@sveltejs/kit';
import { getJson } from '$lib/data';
import type { KrMeta, KrPlant } from '$lib/intl/kr';

// Every plant is pre-rendered (static/v1/intl/kr/prerender.json).
export const prerender = 'auto';

export async function load({ fetch, params }) {
	if (!/^[0-9a-f]{8}$/.test(params.id)) error(404, 'No such treatment plant');
	const [p, kr] = await Promise.all([
		getJson<KrPlant>(fetch, `intl/kr/plant/${params.id}.json`, 'treatment plant'),
		getJson<KrMeta>(fetch, 'intl/kr/meta.json', 'country')
	]);
	return { p, kr };
}
