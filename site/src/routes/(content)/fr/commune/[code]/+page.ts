import { error } from '@sveltejs/kit';
import { getJson } from '$lib/data';
import type { FrCommune, FrMeta } from '$lib/intl/fr';

export const prerender = 'auto';

export async function load({ fetch, params }) {
	if (!/^[0-9][0-9AB][0-9]{3}$/.test(params.code)) error(404, 'No such commune');
	const [commune, fr] = await Promise.all([
		getJson<FrCommune>(fetch, `intl/fr/commune/${params.code}.json`, 'commune'),
		getJson<FrMeta>(fetch, 'intl/fr/meta.json')
	]);
	return { commune, fr };
}
