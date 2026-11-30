import { getJson } from '$lib/data';
import type { InMeta, SearchItem } from '$lib/intl/in';

export async function load({ fetch }) {
	const [india, search] = await Promise.all([
		getJson<InMeta>(fetch, 'intl/in/meta.json', 'country'),
		getJson<SearchItem[]>(fetch, 'intl/in/search.json', 'country')
	]);
	return { india, search };
}
