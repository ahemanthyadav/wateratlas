/// <reference types="@sveltejs/kit" />
/// <reference no-default-lib="true"/>
/// <reference lib="esnext" />
/// <reference lib="webworker" />
import { build, files, version } from '$service-worker';

// Makes the site installable and usable offline for places already visited:
//   - the app shell (code, styles, icons) is cached on install;
//   - pages and /v1/ JSON are cached as they are viewed, and refreshed in the
//     background when online;
//   - map tiles and bulk downloads are never cached here.
const sw = self as unknown as ServiceWorkerGlobalScope;
const SHELL = `shell-${version}`;
const SEEN = 'seen-v1';
const shell = new Set([...build, ...files]);

sw.addEventListener('install', (e) => {
	e.waitUntil(caches.open(SHELL).then((c) => c.addAll([...shell])).then(() => sw.skipWaiting()));
});

sw.addEventListener('activate', (e) => {
	e.waitUntil(
		caches.keys()
			.then((keys) => Promise.all(keys.filter((k) => k !== SHELL && k !== SEEN).map((k) => caches.delete(k))))
			.then(() => sw.clients.claim())
	);
});

sw.addEventListener('fetch', (e) => {
	const req = e.request;
	const url = new URL(req.url);
	if (req.method !== 'GET' || url.origin !== location.origin || req.headers.has('range')) return;
	if (url.pathname.startsWith('/v1/tiles/') || url.pathname.startsWith('/v1/download/')) return;

	if (shell.has(url.pathname)) {
		e.respondWith(caches.match(req).then((hit) => hit ?? fetch(req)));
		return;
	}
	const isData = url.pathname.startsWith('/v1/');
	if (!isData && req.mode !== 'navigate') return;

	e.respondWith((async () => {
		const cache = await caches.open(SEEN);
		const hit = await cache.match(req);
		const fresh = fetch(req).then((res) => {
			if (res.ok) cache.put(req, res.clone());
			return res;
		});
		if (isData && hit) {           // data: answer from cache, refresh behind
			fresh.catch(() => undefined);
			return hit;
		}
		try {
			return await fresh;          // pages: network first
		} catch (err) {
			if (hit) return hit;
			throw err;
		}
	})());
});
