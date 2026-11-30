import { getJson } from '$lib/data';
import type { SiMeta } from '$lib/intl/si';

export async function load({ fetch }) {
	return { si: await getJson<SiMeta>(fetch, 'intl/si/meta.json', 'page') };
}
