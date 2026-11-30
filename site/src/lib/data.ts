import { error } from '@sveltejs/kit';

// Where the /v1/ data files live. Same origin by default; set VITE_DATA_BASE at
// build time (for example to an R2 bucket URL) to serve them from elsewhere.
export const DATA_BASE =
	((import.meta.env.VITE_DATA_BASE as string | undefined) ?? '').replace(/\/$/, '') + '/v1';

export const dataUrl = (path: string): string => `${DATA_BASE}/${path}`;

type Fetch = typeof fetch;

export async function getJson<T>(f: Fetch, path: string, what = 'page'): Promise<T> {
	const r = await f(dataUrl(path));
	if (r.status === 404) error(404, `No such ${what}`);
	if (!r.ok) error(r.status, `Could not load data (${r.status})`);
	return (await r.json()) as T;
}
