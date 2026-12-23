import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import { App } from './App';
import { EN } from './lib/lang';
import './styles/app.css';

// HTML'de hazır gelen giriş metni (tools/etkilesim-atlasi-prerender.js): veriler yüklenene kadar yerinde kalır.
const intro = document.querySelector('[data-intro]')?.innerHTML ?? '';

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <App intro={intro} />
  </StrictMode>,
);

// İngilizce sayfa (/en/etkilesim-atlasi/) bu klasörün dışındadır; çevrimdışı kopyası yoktur.
if ('serviceWorker' in navigator && import.meta.env.PROD && !EN) {
  addEventListener('load', () => {
    navigator.serviceWorker.register('./sw.js').catch(() => {
      /* çevrimdışı önbellek isteğe bağlıdır */
    });
  });
}
