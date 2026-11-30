import { error } from '@sveltejs/kit';
import { getJson } from '$lib/data';
import type { SystemFile } from '$lib/types';

// Larger utilities are pre-rendered (see svelte.config.js); the rest are
// rendered in the browser from the same data file.
export const prerender = 'auto';

export async function load({ fetch, params }) {
	if (!/^[A-Z0-9]{9}$/.test(params.pwsid)) error(404, 'No such utility');
	return { system: await getJson<SystemFile>(fetch, `system/${params.pwsid}.json`, 'utility') };
}
