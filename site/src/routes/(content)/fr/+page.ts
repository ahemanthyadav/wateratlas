import { getJson } from '$lib/data';
import type { FrMeta } from '$lib/intl/fr';

export async function load({ fetch }) {
	return { fr: await getJson<FrMeta>(fetch, 'intl/fr/meta.json', 'page') };
}
