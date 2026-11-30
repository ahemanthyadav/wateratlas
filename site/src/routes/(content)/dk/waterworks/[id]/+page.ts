import { error } from '@sveltejs/kit';
import { getJson } from '$lib/data';
import type { DkMeta, DkWaterworks } from '$lib/intl/dk';

// The larger waterworks are pre-rendered (static/v1/intl/dk/prerender.json);
// the rest render in the browser from the same data file.
export const prerender = 'auto';

export async function load({ fetch, params }) {
	if (!/^\d{1,9}$/.test(params.id)) error(404, 'No such waterworks');
	const [w, dk] = await Promise.all([
		getJson<DkWaterworks>(fetch, `intl/dk/waterworks/${params.id}.json`, 'waterworks'),
		getJson<DkMeta>(fetch, 'intl/dk/meta.json', 'country')
	]);
	return { w, dk };
}
