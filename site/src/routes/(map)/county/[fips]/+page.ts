import { error } from '@sveltejs/kit';
import { getJson } from '$lib/data';
import type { CountyFile } from '$lib/types';

export async function load({ fetch, params }) {
	if (!/^\d{5}$/.test(params.fips)) error(404, 'No such county');
	return await getJson<CountyFile>(fetch, `county/${params.fips}.json`, 'county');
}
