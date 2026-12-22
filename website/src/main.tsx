import { ViteReactSSG } from 'vite-react-ssg';
import { reloadOnce } from './lib/reloadOnce';
import { routes } from './routes';
import './components/chapter/FigureFlip.css';
import './pages/BookExcerpt.css';
import './index.css';

if (typeof window !== 'undefined') {
  window.addEventListener('vite:preloadError', () => {
    const appStarted = '__VITE_REACT_SSG_CONTEXT__' in window;
    if (!appStarted) reloadOnce();
  });
}

export const createRoot = ViteReactSSG({ routes });
