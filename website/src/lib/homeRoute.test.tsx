import { describe, it, expect } from 'vitest';
import { homeFor } from '../routes';
import { Press } from '../pages/Press';
import { Catalogue } from '../pages/Catalogue';

describe('homeFor', () => {
  it('renders the press homepage on aiepress.com', () => {
    expect(homeFor('aiepress.com').type).toBe(Press);
  });

  it('renders book 1 everywhere else, including the build', () => {
    expect(homeFor('fromcopilottocolleague.com').type).toBe(Catalogue);
    expect(homeFor('localhost').type).toBe(Catalogue);
    expect(homeFor(undefined).type).toBe(Catalogue);
  });
});
