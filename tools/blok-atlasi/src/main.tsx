import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import { App } from './App';
import { applyTheme } from './pages/About';
import { readStore } from './lib/storage';
import './styles/app.css';

applyTheme(readStore<'system' | 'light' | 'dark'>('theme', 'system'));

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <App />
  </StrictMode>,
);

// Çevrimdışı kullanım: yalnızca üretim derlemesinde service worker kaydedilir.
if (import.meta.env.PROD && 'serviceWorker' in navigator) {
  window.addEventListener('load', () => {
    navigator.serviceWorker.register('./sw.js').catch(() => {
      /* desteklenmeyen ortamlarda uygulama çevrimiçi çalışmaya devam eder */
    });
  });
}
