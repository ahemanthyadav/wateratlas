import { error } from '@sveltejs/kit';
import { getJson } from '$lib/data';
import type { BrMeta, BrMunicipio } from '$lib/intl/br';

export const prerender = 'auto';

export async function load({ fetch, params }) {
	if (!/^[1-5][0-9]{6}$/.test(params.code)) error(404, 'No such município');
	const [municipio, br] = await Promise.all([
		getJson<BrMunicipio>(fetch, `intl/br/municipio/${params.code}.json`, 'município'),
		getJson<BrMeta>(fetch, 'intl/br/meta.json')
	]);
	return { municipio, br };
}
