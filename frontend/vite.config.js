import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import tailwindcss from '@tailwindcss/vite';

const headers = {
  'Cache-Control': 'no-store',
  'Referrer-Policy': 'no-referrer',
  'Permissions-Policy': 'camera=(), microphone=(), geolocation=()',
  'X-Content-Type-Options': 'nosniff',
  'Content-Security-Policy': "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; connect-src 'self' http://127.0.0.1:8765 ws://127.0.0.1:5173 ws://localhost:5173; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'",
};
export default defineConfig({
  plugins: [react(), tailwindcss()],
  // React Refresh inserta un preámbulo inline solo durante el desarrollo.
  server: { host: '127.0.0.1', port: 5173, strictPort: true,
    headers: { ...headers, 'Content-Security-Policy': headers['Content-Security-Policy'].replace("script-src 'self'", "script-src 'self' 'unsafe-inline'") },
    cors: { origin: ['http://127.0.0.1:5173', 'http://localhost:5173'] } },
  preview: { host: '127.0.0.1', port: 4173, strictPort: true, headers },
});
