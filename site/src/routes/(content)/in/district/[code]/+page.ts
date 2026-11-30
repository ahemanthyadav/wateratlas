import { error } from '@sveltejs/kit';
import { getJson } from '$lib/data';
import type { DistrictFile, InMeta } from '$lib/intl/in';

export async function load({ fetch, params }) {
	if (!/^\d{1,4}$/.test(params.code)) error(404, 'No such district');
	const [district, india] = await Promise.all([
		getJson<DistrictFile>(fetch, `intl/in/district/${params.code}.json`, 'district'),
		getJson<InMeta>(fetch, 'intl/in/meta.json', 'country')
	]);
	return { district, india };
}
