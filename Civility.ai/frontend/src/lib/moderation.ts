export interface ModerationScores {
  cyberbullying: number;
  harassment: number;
  threat: number;
  profanity: number;
  spam: number;
  selfHarm: number;
  sexualContent: number;
}

export interface ModerationResult {
  id: string;
  inputText: string;
  inputType: 'text' | 'audio' | 'image' | 'video';
  scores: ModerationScores;
  averageScore: number;
  decision: 'blocked' | 'review' | 'safe';
  reasons: string[];
  timestamp: Date;
  language?: string;
  explanation?: string;
}

const CATEGORY_LABELS: Record<keyof ModerationScores, string> = {
  cyberbullying: 'Cyberbullying',
  harassment: 'Harassment',
  threat: 'Threat',
  profanity: 'Profanity',
  spam: 'Spam',
  selfHarm: 'Self-harm',
  sexualContent: 'Adult Content',
};

const API_BASE_URL = 'http://localhost:8000/api/moderate';

export async function analyzeContent(text: string, file: File | null, inputType: 'text' | 'audio' | 'image' | 'video'): Promise<ModerationResult> {
  const payload = new FormData();
  let url = `${API_BASE_URL}/${inputType}`;
  let inputText = text;

  if (inputType === 'text') {
    payload.append('text', text);
  } else if (file) {
    inputText = file.name;
    payload.append('file', file);
  } else {
    throw new Error("Missing text or file for analysis");
  }

  const response = await fetch(url, {
    method: 'POST',
    body: payload,
  });

  if (!response.ok) {
    throw new Error(`API error: ${response.statusText}`);
  }

  const data = await response.json();
  
  // ensure mapping to scores with sensible defaults
  const bScores = data.scores || {};
  const scores: ModerationScores = {
    cyberbullying: bScores.cyberbullying || 0,
    harassment: bScores.harassment || 0,
    threat: bScores.threat || 0,
    profanity: bScores.profanity || 0,
    spam: bScores.spam || 0,
    selfHarm: bScores.selfHarm || 0,
    sexualContent: bScores.sexualContent || 0,
  };

  const values = Object.values(scores);
  const averageScore = Math.round(values.reduce((a, b) => a + Number(b), 0) / values.length);

  let decision: ModerationResult['decision'];
  if (averageScore >= 50 || Object.values(scores).some(v => v >= 50)) decision = 'blocked';
  else if (averageScore >= 25 || Object.values(scores).some(v => v >= 25)) decision = 'review';
  else decision = 'safe';

  const reasons = (Object.entries(scores) as [keyof ModerationScores, number][])
    .filter(([, score]) => score > 50)
    .map(([key]) => CATEGORY_LABELS[key]);

  return {
    id: crypto.randomUUID(),
    inputText: data.processed_text || inputText,
    inputType,
    scores,
    averageScore,
    decision,
    reasons,
    timestamp: new Date(),
    language: 'English',
    explanation: data.explanation,
  };
}

export { CATEGORY_LABELS };