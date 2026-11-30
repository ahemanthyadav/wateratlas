import adapter from '@sveltejs/adapter-static';
import { vitePreprocess } from '@sveltejs/vite-plugin-svelte';
import { existsSync, readFileSync, readdirSync } from 'node:fs';

// The pipeline decides which pages get pre-rendered (static/v1/index/prerender.json):
// every county and state, and community systems above a size cut-off. Smaller
// utilities are rendered in the browser through the fallback page.
// PRERENDER=counties | none trims the list for faster local builds.
const listFile = 'static/v1/index/prerender.json';
const list = existsSync(listFile)
	? JSON.parse(readFileSync(listFile, 'utf8'))
	: { counties: [], states: [], systems: [] };
const mode = process.env.PRERENDER ?? 'all';

// Countries outside the US (docs/INTERNATIONAL.md): each export writes its own list, so a
// new country is picked up as soon as its pipeline has run.
// Each country's list is ordered most important first; only the first INTL_PRERENDER_MAX
// (default 450) are pre-rendered so the whole build stays under the ~20,000-file limit of
// Cloudflare Pages. The rest render in the browser through the 404.html fallback.
const intlDir = 'static/v1/intl';
const intlMax = Number(process.env.INTL_PRERENDER_MAX ?? 450);
const intl = (existsSync(intlDir) ? readdirSync(intlDir) : []).flatMap((cc) => {
	const f = `${intlDir}/${cc}/prerender.json`;
	if (!existsSync(f)) return [];
	const paths = JSON.parse(readFileSync(f, 'utf8'));
	return mode === 'all' ? paths.slice(0, intlMax) : paths.filter((p) => p === `/${cc}`);
});

const entries = [
	'/', '/map', '/about', '/data', '/wells', '/corrections', '/changes', '/states',
	'/contaminants', '/international', '/sitemap.xml',
	...intl,
	...list.states.map((s) => `/state/${s}`),
	...(mode === 'none' ? [] : list.counties.map((f) => `/county/${f}`)),
	...(mode === 'all' ? list.systems.map((p) => `/utility/${p}`) : [])
];

/** @type {import('@sveltejs/kit').Config} */
export default {
	preprocess: vitePreprocess(),
	kit: {
		adapter: adapter({ fallback: '404.html' }),
		// The service worker pre-caches the app shell only, never the 50k data files.
		serviceWorker: { files: (path) => !path.startsWith('v1/') },
		prerender: {
			entries,
			crawl: false, // county pages link to every utility; crawling would render all 49k
			concurrency: 8,
			handleHttpError: 'fail',
			handleMissingId: 'ignore',
			handleUnseenRoutes: 'ignore' // PRERENDER=none or counties leaves dynamic routes to the browser
		}
	}
};
