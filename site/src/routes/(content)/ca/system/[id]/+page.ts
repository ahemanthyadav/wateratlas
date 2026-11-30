import { error } from '@sveltejs/kit';
import { getJson } from '$lib/data';
import type { CaMeta, CaSystem } from '$lib/intl/ca';

// Systems with the most results are pre-rendered (intl/ca/prerender.json); the rest
// are rendered in the browser from the same data file.
export const prerender = 'auto';

export async function load({ fetch, params }) {
	if (!/^\d{9}$/.test(params.id)) error(404, 'No such drinking-water system');
	const [system, ca] = await Promise.all([
		getJson<CaSystem>(fetch, `intl/ca/system/${params.id}.json`, 'drinking-water system'),
		getJson<CaMeta>(fetch, 'intl/ca/meta.json')
	]);
	return { system, ca };
}
