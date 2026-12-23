const RELOADED_AT_KEY = 'book:reloaded-after-error-at';
const RETRY_AFTER_MS = 10_000;

export const reloadOnce = (): boolean => {
  try {
    const reloadedAt = Number(sessionStorage.getItem(RELOADED_AT_KEY) ?? 0);
    if (Date.now() - reloadedAt < RETRY_AFTER_MS) return false;
    sessionStorage.setItem(RELOADED_AT_KEY, String(Date.now()));
  } catch {
    return false;
  }
  window.location.reload();
  return true;
};
