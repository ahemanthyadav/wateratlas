import { getJson } from '$lib/data';
import type { ChangesFile } from '$lib/types';

export async function load({ fetch }) {
	return { changes: await getJson<ChangesFile>(fetch, 'changes/latest.json') };
}
