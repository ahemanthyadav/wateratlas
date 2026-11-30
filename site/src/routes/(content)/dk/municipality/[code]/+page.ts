import { error } from '@sveltejs/kit';
import { getJson } from '$lib/data';
import type { DkMeta, DkMunicipality } from '$lib/intl/dk';

export const prerender = 'auto';

export async function load({ fetch, params }) {
	if (!/^\d{3}$/.test(params.code)) error(404, 'No such municipality');
	const [m, dk] = await Promise.all([
		getJson<DkMunicipality>(fetch, `intl/dk/municipality/${params.code}.json`, 'municipality'),
		getJson<DkMeta>(fetch, 'intl/dk/meta.json', 'country')
	]);
	return { m, dk };
}
