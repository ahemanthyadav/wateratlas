import { getJson } from '$lib/data';
import type { DkMeta } from '$lib/intl/dk';

export const prerender = true;

export async function load({ fetch }) {
	return { dk: await getJson<DkMeta>(fetch, 'intl/dk/meta.json', 'country') };
}
