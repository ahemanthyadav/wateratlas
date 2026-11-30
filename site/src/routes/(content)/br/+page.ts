import { getJson } from '$lib/data';
import type { BrMeta } from '$lib/intl/br';

export async function load({ fetch }) {
	return { br: await getJson<BrMeta>(fetch, 'intl/br/meta.json', 'page') };
}
