import { error } from '@sveltejs/kit';
import { bySlug, CONTAMINANTS } from '$lib/contaminants';

export const entries = () => CONTAMINANTS.map((c) => ({ slug: c.slug }));

export function load({ params }) {
	const contaminant = bySlug(params.slug);
	if (!contaminant) error(404, 'No such contaminant');
	return { contaminant };
}
