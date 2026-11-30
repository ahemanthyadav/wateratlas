import { error } from '@sveltejs/kit';
import { getJson } from '$lib/data';
import type { StateFile } from '$lib/types';

export async function load({ fetch, params }) {
	if (!/^[A-Z]{2}$/.test(params.st)) error(404, 'No such state');
	return await getJson<StateFile>(fetch, `state/${params.st}.json`, 'state');
}
