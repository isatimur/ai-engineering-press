import { useSyncExternalStore } from 'react';
import { useSearchParams } from 'react-router-dom';

const NO_PARAMS = new URLSearchParams();
const neverChanges = () => () => {};

export const useHydrated = (): boolean =>
  useSyncExternalStore(
    neverChanges,
    () => true,
    () => false,
  );

export const useHydratedSearchParams = (): URLSearchParams => {
  const [params] = useSearchParams();
  return useHydrated() ? params : NO_PARAMS;
};
