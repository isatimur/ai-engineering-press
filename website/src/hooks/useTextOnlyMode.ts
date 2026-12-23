import { useCallback, useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import {
  isTextOnlyFromSearch,
  saveTextOnlyPreference,
  syncTextOnlyUrl,
} from '../lib/readerMode';
import { useHydrated } from './useHydrated';

export function useTextOnlyMode() {
  const [searchParams] = useSearchParams();
  const hydrated = useHydrated();
  const [textOnly, setTextOnly] = useState(
    () => hydrated && isTextOnlyFromSearch(searchParams.toString()),
  );

  useEffect(() => {
    setTextOnly(isTextOnlyFromSearch(searchParams.toString()));
  }, [searchParams]);

  const toggleTextOnly = useCallback(() => {
    setTextOnly((prev) => {
      const next = !prev;
      saveTextOnlyPreference(next);
      syncTextOnlyUrl(next);
      return next;
    });
  }, []);

  const setTextOnlyMode = useCallback((on: boolean) => {
    setTextOnly(on);
    saveTextOnlyPreference(on);
    syncTextOnlyUrl(on);
  }, []);

  return { textOnly, toggleTextOnly, setTextOnlyMode };
}
