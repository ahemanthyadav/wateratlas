import { error } from '@sveltejs/kit';
import { getJson } from '$lib/data';
import type { SiMeta, SiZone } from '$lib/intl/si';

// Zones serving the most users are pre-rendered (intl/si/prerender.json); the rest
// are rendered in the browser from the same data file.
export const prerender = 'auto';

export async function load({ fetch, params }) {
	if (!/^[0-9]{1,6}$/.test(params.id)) error(404, 'No such supply zone');
	const [zone, si] = await Promise.all([
		getJson<SiZone>(fetch, `intl/si/zone/${params.id}.json`, 'supply zone'),
		getJson<SiMeta>(fetch, 'intl/si/meta.json')
	]);
	return { zone, si };
}
