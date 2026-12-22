import { readFileSync } from 'node:fs';

const countWords = (text) => text.trim().split(/\s+/).filter(Boolean).length;

export const wordCountModule = (file) => `export default ${countWords(readFileSync(file, 'utf8'))};`;

export const wordCountImports = () => ({
  name: 'word-count-imports',
  load(id) {
    return id.endsWith('.md?words') ? wordCountModule(id.slice(0, -'?words'.length)) : null;
  },
});
