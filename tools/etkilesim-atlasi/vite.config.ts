import { defineConfig } from 'vitest/config';
import react from '@vitejs/plugin-react';

// Göreli base: site herhangi bir alt dizinde yeniden derlemeden çalışır.
// Veri dosyaları (src/data) içerik özetli adlarla dist/assets altına kopyalanır.
export default defineConfig({
  base: './',
  plugins: [react()],
  assetsInclude: ['**/*.bin'],
  build: {
    target: 'es2020',
    sourcemap: false,
    assetsInlineLimit: 0,
  },
  test: {
    environment: 'node',
    include: ['test/**/*.test.ts'],
  },
});
