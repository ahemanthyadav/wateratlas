import { getJson } from '$lib/data';
import type { EeMeta } from '$lib/intl/ee';

export async function load({ fetch }) {
	return { ee: await getJson<EeMeta>(fetch, 'intl/ee/meta.json', 'page') };
}
