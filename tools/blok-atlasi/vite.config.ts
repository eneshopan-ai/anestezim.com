import { defineConfig } from 'vitest/config';
import react from '@vitejs/plugin-react';

// Göreli base: uygulama GitHub Pages'te /<repo>/ altında ya da herhangi bir
// alt dizinde yeniden derlemeden çalışır. Yönlendirme HashRouter ile yapılır.
export default defineConfig({
  base: './',
  plugins: [react()],
  build: {
    target: 'es2020',
    sourcemap: false,
  },
  test: {
    environment: 'node',
    include: ['test/**/*.test.ts'],
  },
});
