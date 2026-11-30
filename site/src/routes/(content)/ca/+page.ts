import { getJson } from '$lib/data';
import type { CaMeta } from '$lib/intl/ca';

export async function load({ fetch }) {
	return { ca: await getJson<CaMeta>(fetch, 'intl/ca/meta.json', 'page') };
}
