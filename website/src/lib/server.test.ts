import { spawn, type ChildProcess } from 'node:child_process';
import { once } from 'node:events';
import { request } from 'node:http';
import { createServer, type AddressInfo } from 'node:net';
import { fileURLToPath } from 'node:url';
import { afterAll, beforeAll, describe, expect, it } from 'vitest';

const serverFile = fileURLToPath(new URL('../../server.js', import.meta.url));

const freePort = async (): Promise<number> => {
  const probe = createServer().listen(0, '127.0.0.1');
  await once(probe, 'listening');
  const { port } = probe.address() as AddressInfo;
  probe.close();
  await once(probe, 'close');
  return port;
};

const statusOf = (port: number, path: string, headers = {}): Promise<number | undefined> =>
  new Promise((resolve, reject) => {
    request({ host: '127.0.0.1', port, path, headers, agent: false }, (response) => {
      response.resume();
      resolve(response.statusCode);
    })
      .on('error', reject)
      .end();
  });

describe('server.js', () => {
  let server: ChildProcess;
  let port: number;

  beforeAll(async () => {
    port = await freePort();
    server = spawn(process.execPath, [serverFile], {
      env: { ...process.env, PORT: String(port) },
      stdio: ['ignore', 'pipe', 'ignore'],
    });
    await once(server.stdout!, 'data');
  });

  afterAll(() => {
    server.kill();
  });

  it('answers 400 to a malformed URL or host and keeps running', async () => {
    expect(await statusOf(port, '/%')).toBe(400);
    expect(await statusOf(port, '/%E0%A4%A')).toBe(400);
    expect(await statusOf(port, '/', { host: 'bad host' })).toBe(400);
    expect(server.exitCode).toBeNull();
  });
});
