import { sveltekit } from '@sveltejs/kit/vite';
import { defineConfig, loadEnv } from 'vite';

export default defineConfig(({ mode }) => {
	const env = loadEnv(mode, process.cwd(), '');
	const backendUrl = env.VITE_BACKEND_URL || 'http://localhost:7500';
	const allowedHosts = env.VITE_ALLOWED_HOSTS?.split(',') || [];

	console.log(`[Vite Startup] Proxy target URL is: ${backendUrl}`);
	if (allowedHosts.length > 0) {
		console.log(`[Vite Startup] Allowed hosts: ${allowedHosts.join(', ')}`);
	}
	
	return {
		plugins: [sveltekit()],
		server: {
			proxy: {
				'/api': {
					target: backendUrl,
					changeOrigin: true
				}
			},
			host: '0.0.0.0',
			allowedHosts
		}
	};
});
