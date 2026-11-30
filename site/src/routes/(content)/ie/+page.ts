import { getJson } from '$lib/data';
import type { IeMeta, IeOverview } from '$lib/intl/ie';

export const prerender = true;

export async function load({ fetch }) {
	const [ie, overview] = await Promise.all([
		getJson<IeMeta>(fetch, 'intl/ie/meta.json'),
		getJson<IeOverview>(fetch, 'intl/ie/overview.json')
	]);
	return { ie, overview };
}
