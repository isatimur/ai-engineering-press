import { useCallback, useMemo, useRef, useState, type ReactNode } from 'react';
import { GlossaryDrawer } from '../components/drawers/GlossaryDrawer';
import { GlossaryContext } from '../lib/glossaryContext';

export const GlossaryProvider = ({ children }: { children: ReactNode }) => {
  const [termId, setTermId] = useState<string | null>(null);
  const triggerRef = useRef<HTMLElement | null>(null);

  const open = useCallback((id: string) => {
    triggerRef.current = document.activeElement as HTMLElement | null;
    setTermId(id);
  }, []);

  const close = useCallback(() => {
    setTermId(null);
    triggerRef.current?.focus({ preventScroll: true });
  }, []);

  const value = useMemo(() => ({ open }), [open]);

  return (
    <GlossaryContext.Provider value={value}>
      {children}
      <GlossaryDrawer termId={termId} onClose={close} />
    </GlossaryContext.Provider>
  );
};
