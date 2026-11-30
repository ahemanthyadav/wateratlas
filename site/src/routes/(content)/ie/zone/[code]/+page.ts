import { error } from '@sveltejs/kit';
import { getJson } from '$lib/data';
import type { IeMeta, IeZone } from '$lib/intl/ie';

// Every zone is listed in intl/ie/prerender.json; any other code renders in the browser.
export const prerender = 'auto';

export async function load({ fetch, params }) {
	if (!/^[0-9]{4}PUB[0-9]{4}$/.test(params.code)) error(404, 'No such supply zone');
	const [ie, zone] = await Promise.all([
		getJson<IeMeta>(fetch, 'intl/ie/meta.json'),
		getJson<IeZone>(fetch, `intl/ie/zone/${params.code}.json`, 'supply zone')
	]);
	return { ie, zone };
}
