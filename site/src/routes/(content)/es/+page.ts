import { getJson } from '$lib/data';
import type { EsMeta } from '$lib/intl/es';

export async function load({ fetch }) {
	return { es: await getJson<EsMeta>(fetch, 'intl/es/meta.json', 'page') };
}
