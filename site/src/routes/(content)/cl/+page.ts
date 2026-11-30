import { getJson } from '$lib/data';
import type { ClMeta } from '$lib/intl/cl';

export async function load({ fetch }) {
	return { cl: await getJson<ClMeta>(fetch, 'intl/cl/meta.json', 'page') };
}
