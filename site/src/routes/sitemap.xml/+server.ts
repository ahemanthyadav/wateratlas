import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { CONTAMINANTS } from '$lib/contaminants';

export const prerender = true;

// Absolute URLs need the site's address; set VITE_SITE_URL at build time.
// Lists the pre-rendered pages only (see svelte.config.js).
export function GET() {
	const base = ((import.meta.env.VITE_SITE_URL as string | undefined) ?? '').replace(/\/$/, '');
	const list = JSON.parse(readFileSync('static/v1/index/prerender.json', 'utf8')) as {
		counties: string[]; states: string[]; systems: string[];
	};
	const paths = [
		'/', '/map', '/states', '/contaminants', '/wells', '/changes', '/data', '/about', '/corrections',
		...CONTAMINANTS.map((c) => `/contaminants/${c.slug}`),
		...list.states.map((s) => `/state/${s}`),
		...list.counties.map((f) => `/county/${f}`),
		...list.systems.map((p) => `/utility/${p}`),
		'/international',
		...(existsSync('static/v1/intl') ? readdirSync('static/v1/intl') : []).flatMap((cc) => {
			const f = `static/v1/intl/${cc}/prerender.json`;
			// Same cap as svelte.config.js: list only pages that are pre-rendered.
			const max = Number(process.env.INTL_PRERENDER_MAX ?? 450);
			return existsSync(f) ? (JSON.parse(readFileSync(f, 'utf8')) as string[]).slice(0, max) : [];
		})
	];
	const xml =
		'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
		paths.map((p) => `<url><loc>${base}${p}</loc></url>`).join('\n') + '\n</urlset>\n';
	return new Response(xml, { headers: { 'Content-Type': 'application/xml' } });
}
