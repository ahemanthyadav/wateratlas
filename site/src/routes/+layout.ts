import { getJson } from '$lib/data';
import type { Meta } from '$lib/types';

export const prerender = true;

export async function load({ fetch }) {
	return { meta: await getJson<Meta>(fetch, 'meta.json') };
}
