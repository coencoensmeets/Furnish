const api = { target: 'http://localhost:5180', changeOrigin: true, headers: { origin: 'http://localhost:5180' } };
export default { base: './', build: { target: 'es2022', chunkSizeWarningLimit: 900 }, server: { port: 5181, proxy: { '/api': api, '/houses': api, '/elements': api } } };
