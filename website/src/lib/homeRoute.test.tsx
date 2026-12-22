import { afterEach, describe, it, expect, vi } from 'vitest';
import { routes } from '../routes';
import { Press } from '../pages/Press';
import { Catalogue } from '../pages/Catalogue';

const homeRoute = routes[0].children!.find((route) => route.index)!;

const homeOn = async (hostname: string | undefined) => {
  vi.stubGlobal('window', hostname && { location: { hostname } });
  const home = await homeRoute.lazy!();
  return 'Component' in home ? home.Component : undefined;
};

afterEach(() => vi.unstubAllGlobals());

describe('home route', () => {
  it('renders the press homepage on aiepress.com', async () => {
    expect(await homeOn('aiepress.com')).toBe(Press);
  });

  it('renders book 1 everywhere else, including the build', async () => {
    expect(await homeOn('fromcopilottocolleague.com')).toBe(Catalogue);
    expect(await homeOn('localhost')).toBe(Catalogue);
    expect(await homeOn(undefined)).toBe(Catalogue);
  });
});
