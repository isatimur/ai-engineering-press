import { useState } from 'react';

export const ShareButton = ({ title, className = '' }: { title: string; className?: string }) => {
  const [copied, setCopied] = useState(false);

  const share = async () => {
    const url = window.location.href.split('#')[0];
    if (navigator.share) {
      try {
        await navigator.share({ title, url });
        return;
      } catch {
      }
    }
    try {
      await navigator.clipboard.writeText(url);
      setCopied(true);
      window.setTimeout(() => setCopied(false), 2000);
    } catch {
    }
  };

  return (
    <button type="button" onClick={share} className={className} aria-live="polite">
      {copied ? 'Link copied ✓' : 'Share'}
    </button>
  );
};
