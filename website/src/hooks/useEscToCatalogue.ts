import { useEffect } from 'react';
import { useNavigate } from 'react-router-dom';

export const CATALOGUE_PATH = '/';

type KeyLike = {
  key: string;
  defaultPrevented: boolean;
  altKey?: boolean;
  ctrlKey?: boolean;
  metaKey?: boolean;
  shiftKey?: boolean;
  target: EventTarget | null;
};

const TYPING_TAGS = new Set(['INPUT', 'TEXTAREA', 'SELECT']);

const isTyping = (target: EventTarget | null): boolean => {
  const el = target as { tagName?: string; isContentEditable?: boolean } | null;
  if (!el) return false;
  return Boolean(el.isContentEditable) || (el.tagName !== undefined && TYPING_TAGS.has(el.tagName));
};

export const shouldEscToCatalogue = (e: KeyLike, dialogOpen: boolean): boolean =>
  e.key === 'Escape' &&
  !e.defaultPrevented &&
  !e.altKey &&
  !e.ctrlKey &&
  !e.metaKey &&
  !e.shiftKey &&
  !dialogOpen &&
  !isTyping(e.target);

export const useEscToCatalogue = () => {
  const navigate = useNavigate();
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      const dialogOpen = document.querySelector('[aria-modal="true"]') !== null;
      if (shouldEscToCatalogue(e, dialogOpen)) navigate(CATALOGUE_PATH);
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [navigate]);
};
