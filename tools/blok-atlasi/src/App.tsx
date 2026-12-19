import { useEffect } from 'react';
import { HashRouter, Route, Routes, useLocation } from 'react-router-dom';
import { CiteProvider } from './components/Cite';
import { TabBar } from './components/Chrome';
import { AboutPage } from './pages/About';
import { BlockPage, NotesPage } from './pages/Block';
import { DailyPage } from './pages/Daily';
import { Home } from './pages/Home';
import { NotFound } from './pages/NotFound';
import { ReaderPage } from './pages/Reader';
import { RegionPage } from './pages/Region';
import { SavedPage } from './pages/Saved';
import { SearchPage } from './pages/Search';
import { SectionPage } from './pages/Section';
import { LastPage, ToolsPage } from './pages/Tools';

function ScrollToTop() {
  const { pathname } = useLocation();
  useEffect(() => {
    window.scrollTo({ top: 0 });
  }, [pathname]);
  return null;
}

// GitHub Pages sunucu tarafı yönlendirme desteklemediği için HashRouter
// kullanılır: derin bağlantılar (#/blok/aksiller) yenilemede de çalışır.
export function App() {
  return (
    <HashRouter>
      <CiteProvider>
        <ScrollToTop />
        <main className="app">
          <Routes>
            <Route path="/" element={<Home />} />
            <Route path="/bolge/:id" element={<RegionPage />} />
            <Route path="/blok/:id" element={<BlockPage />} />
            <Route path="/blok/:id/oku/:n" element={<ReaderPage />} />
            <Route path="/blok/:id/ozet" element={<NotesPage />} />
            <Route path="/blok/:id/ozet/:section" element={<SectionPage />} />
            <Route path="/kayitli" element={<SavedPage />} />
            <Route path="/ara" element={<SearchPage />} />
            <Route path="/gunluk" element={<DailyPage />} />
            <Route path="/araclar" element={<ToolsPage />} />
            <Route path="/araclar/last" element={<LastPage />} />
            <Route path="/hakkinda" element={<AboutPage />} />
            <Route path="*" element={<NotFound />} />
          </Routes>
        </main>
        <TabBar />
      </CiteProvider>
    </HashRouter>
  );
}
