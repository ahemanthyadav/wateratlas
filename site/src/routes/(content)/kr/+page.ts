import { getJson } from '$lib/data';
import type { KrMeta } from '$lib/intl/kr';

export const prerender = true;

export async function load({ fetch }) {
	return { kr: await getJson<KrMeta>(fetch, 'intl/kr/meta.json', 'country') };
}
