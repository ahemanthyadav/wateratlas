import { error } from '@sveltejs/kit';
import { getJson } from '$lib/data';
import type { CaMeta, CaMunicipality } from '$lib/intl/ca';

export const prerender = 'auto';

export async function load({ fetch, params }) {
	if (!/^\d{3,6}$/.test(params.id)) error(404, 'No such municipality');
	const [muni, ca] = await Promise.all([
		getJson<CaMunicipality>(fetch, `intl/ca/municipality/${params.id}.json`, 'municipality'),
		getJson<CaMeta>(fetch, 'intl/ca/meta.json')
	]);
	return { muni, ca };
}
