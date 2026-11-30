import { error } from '@sveltejs/kit';
import { getJson } from '$lib/data';
import type { NzMeta, NzSupply } from '$lib/intl/nz';

// Supplies with a reported population are pre-rendered (intl/nz/prerender.json);
// the rest are rendered in the browser from the same data file.
export const prerender = 'auto';

export async function load({ fetch, params }) {
	if (!/^[A-Z0-9]{6,7}$/.test(params.id)) error(404, 'No such supply');
	const [supply, nz] = await Promise.all([
		getJson<NzSupply>(fetch, `intl/nz/supply/${params.id}.json`, 'supply'),
		getJson<NzMeta>(fetch, 'intl/nz/meta.json')
	]);
	return { supply, nz };
}
