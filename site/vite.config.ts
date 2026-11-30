import { sveltekit } from '@sveltejs/kit/vite';
import { defineConfig } from 'vite';

export default defineConfig({
	plugins: [sveltekit()],
	// The 55k data files would exhaust the system's file watchers.
	server: { port: 5173, host: '127.0.0.1', watch: { ignored: ['**/build/**', '**/static/v1/**'] } },
	preview: { port: 4173, host: '127.0.0.1' }
});
