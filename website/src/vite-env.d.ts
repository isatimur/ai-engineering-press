/// <reference types="vite/client" />

declare module '*.md?words' {
  const wordCount: number;
  export default wordCount;
}
