import { getJson } from '$lib/data';
import type { UyMeta } from '$lib/intl/uy';

export async function load({ fetch }) {
	return { uy: await getJson<UyMeta>(fetch, 'intl/uy/meta.json', 'page') };
}
