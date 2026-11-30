import { getJson } from '$lib/data';
import type { TwMeta } from '$lib/intl/tw';

export async function load({ fetch }) {
	return { tw: await getJson<TwMeta>(fetch, 'intl/tw/meta.json', 'page') };
}
