import tailwindcss from '@tailwindcss/vite';
import react from '@vitejs/plugin-react';
import path from 'path';
import {defineConfig} from 'vite';
import 'vite-react-ssg';
import {wordCountImports} from './scripts/word-count.mjs';

export default defineConfig({
  plugins: [wordCountImports(), react(), tailwindcss()],
  resolve: {
    alias: {
      '@': path.resolve(__dirname, '.'),
    },
  },
  server: {
    hmr: process.env.DISABLE_HMR !== 'true',
    watch: process.env.DISABLE_HMR === 'true' ? null : {},
  },
  ssgOptions: {
    dirStyle: 'flat',
    script: 'defer',
  },
});
