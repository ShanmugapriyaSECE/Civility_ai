import { ModerationResult } from './moderation';

const STORAGE_KEY = 'civility-ai-history';

export function getHistory(): ModerationResult[] {
  try {
    const data = localStorage.getItem(STORAGE_KEY);
    if (!data) return [];
    return JSON.parse(data).map((r: ModerationResult) => ({
      ...r,
      timestamp: new Date(r.timestamp),
    }));
  } catch {
    return [];
  }
}

export function addToHistory(result: ModerationResult) {
  const history = getHistory();
  history.unshift(result);
  localStorage.setItem(STORAGE_KEY, JSON.stringify(history.slice(0, 100)));
}

export function getAnalytics() {
  const history = getHistory();
  return {
    total: history.length,
    safe: history.filter(r => r.decision === 'safe').length,
    blocked: history.filter(r => r.decision === 'blocked').length,
    review: history.filter(r => r.decision === 'review').length,
  };
}