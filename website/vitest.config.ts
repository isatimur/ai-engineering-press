import { defineConfig } from 'vitest/config';
import { wordCountImports } from './scripts/word-count.mjs';

export default defineConfig({
  plugins: [wordCountImports()],
  test: {
    environment: 'node',
    include: ['src/**/*.test.ts', 'src/**/*.test.tsx'],
  },
});
