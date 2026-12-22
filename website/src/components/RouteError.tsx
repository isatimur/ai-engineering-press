import { useEffect, useState } from 'react';
import { reloadOnce } from '../lib/reloadOnce';

export const RouteError = () => {
  const [reloadFailed, setReloadFailed] = useState(false);

  useEffect(() => {
    if (!reloadOnce()) setReloadFailed(true);
  }, []);

  if (!reloadFailed) return null;

  return (
    <div className="min-h-screen bg-[var(--color-paper)] text-[var(--color-ink)] flex flex-col items-center justify-center gap-4 font-serif">
      <p className="text-xl">This page did not load.</p>
      <button type="button" onClick={() => window.location.reload()} className="underline">
        Try again
      </button>
      <a href="/" className="underline">← Home</a>
    </div>
  );
};
