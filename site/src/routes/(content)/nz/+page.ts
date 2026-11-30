import { getJson } from '$lib/data';
import type { NzMeta } from '$lib/intl/nz';

export async function load({ fetch }) {
	return { nz: await getJson<NzMeta>(fetch, 'intl/nz/meta.json', 'page') };
}
