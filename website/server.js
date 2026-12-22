import { createReadStream, existsSync, statSync } from 'node:fs';
import { createServer } from 'node:http';
import { extname, join, normalize } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = join(fileURLToPath(new URL('.', import.meta.url)), 'dist');
const port = Number(process.env.PORT || 8080);

const types = {
  '.css': 'text/css; charset=utf-8',
  '.html': 'text/html; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.mp3': 'audio/mpeg',
  '.m4a': 'audio/mp4',
  '.m4b': 'audio/mp4',
  '.svg': 'image/svg+xml',
  '.txt': 'text/plain; charset=utf-8',
  '.woff2': 'font/woff2',
};

const decodedPathname = (request) => {
  try {
    const url = new URL(request.url || '/', `http://${request.headers.host || 'localhost'}`);
    return decodeURIComponent(url.pathname);
  } catch {
    return null;
  }
};

const server = createServer((request, response) => {
  const pathname = decodedPathname(request);
  if (pathname === null) {
    response.writeHead(400, { 'Content-Type': 'text/plain; charset=utf-8' }).end('Bad request');
    return;
  }
  const requestedPath = normalize(pathname).replace(/^(\.\.[/\\])+/, '');
  let filePath = join(root, requestedPath);

  if (!existsSync(filePath)) {
    filePath = join(root, 'index.html');
  } else if (statSync(filePath).isDirectory()) {
    const indexPath = join(filePath, 'index.html');
    filePath = existsSync(indexPath) ? indexPath : join(root, 'index.html');
  }

  const extension = extname(filePath);
  response.setHeader('Content-Type', types[extension] || 'application/octet-stream');
  response.setHeader('Cache-Control', extension === '.html' ? 'no-cache' : 'public, max-age=31536000, immutable');
  createReadStream(filePath).pipe(response);
});

server.listen(port, '0.0.0.0', () => {
  console.log(`Book website listening on ${port}`);
});
