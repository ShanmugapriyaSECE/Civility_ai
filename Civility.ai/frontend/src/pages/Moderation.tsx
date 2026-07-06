import { useState } from 'react';
import { Button } from '@/components/ui/button';
import { Textarea } from '@/components/ui/textarea';
import { ScoreBar } from '@/components/ScoreBar';
import { analyzeContent, CATEGORY_LABELS, ModerationResult, ModerationScores } from '@/lib/moderation';
import { addToHistory } from '@/lib/store';
import {
  Type, Mic, Image, Video, Send, ShieldAlert, ShieldCheck, Clock, Loader2,
  AlertTriangle, MessageSquare, Crosshair, Skull, Mail, Heart, Ban
} from 'lucide-react';
import { cn } from '@/lib/utils';

const categoryIcons: Record<keyof ModerationScores, React.ReactNode> = {
  cyberbullying: <MessageSquare className="w-4 h-4" />,
  harassment: <AlertTriangle className="w-4 h-4" />,
  threat: <Crosshair className="w-4 h-4" />,
  profanity: <Ban className="w-4 h-4" />,
  spam: <Mail className="w-4 h-4" />,
  selfHarm: <Skull className="w-4 h-4" />,
  sexualContent: <Heart className="w-4 h-4" />,
};

const inputTypes = [
  { type: 'text' as const, icon: Type, label: 'Text' },
  { type: 'audio' as const, icon: Mic, label: 'Audio' },
  { type: 'image' as const, icon: Image, label: 'Image' },
  { type: 'video' as const, icon: Video, label: 'Video' },
];

const Moderation = () => {
  const [inputType, setInputType] = useState<'text' | 'audio' | 'image' | 'video'>('text');
  const [text, setText] = useState('');
  const [fileName, setFileName] = useState('');
  const [file, setFile] = useState<File | null>(null);
  const [analyzing, setAnalyzing] = useState(false);
  const [result, setResult] = useState<ModerationResult | null>(null);

  const handleSubmit = async () => {
    if (inputType === 'text' && !text.trim()) return;
    if (inputType !== 'text' && !file) return;

    setAnalyzing(true);
    setResult(null);

    try {
      const res = await analyzeContent(text, file, inputType);
      addToHistory(res);
      setResult(res);
    } catch (error) {
      console.error(error);
      alert("Failed to reach the backend backend server. Is it running?");
    } finally {
      setAnalyzing(false);
    }
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const f = e.target.files?.[0];
    if (f) {
      setFileName(f.name);
      setFile(f);
    }
  };

  const decisionConfig = {
    blocked: { icon: ShieldAlert, label: 'Your content is BLOCKED', bg: 'bg-destructive/10 border-destructive/30', text: 'text-destructive' },
    review: { icon: Clock, label: 'Your content is UNDER REVIEW', bg: 'bg-warning/10 border-warning/30', text: 'text-warning' },
    safe: { icon: ShieldCheck, label: 'Your content is GOOD TO POST', bg: 'bg-success/10 border-success/30', text: 'text-success' },
  };

  return (
    <div className="max-w-4xl mx-auto space-y-6 animate-fade-in">
      <div>
        <h1 className="text-4xl font-heading tracking-wide">MODERATION</h1>
        <p className="text-muted-foreground font-body text-sm">Analyze content for safety and compliance</p>
      </div>

      {/* Input Section */}
      <div className="glass-card rounded-2xl p-6 space-y-5">
        {/* Input type selector */}
        <div className="flex gap-2">
          {inputTypes.map(t => (
            <button
              key={t.type}
              onClick={() => { setInputType(t.type); setFileName(''); setFile(null); }}
              className={cn(
                'flex items-center gap-2 px-4 py-2.5 rounded-xl font-body text-sm transition-all',
                inputType === t.type ? 'gradient-primary text-primary-foreground shadow-md' : 'bg-muted hover:bg-muted/80'
              )}
            >
              <t.icon className="w-4 h-4" />
              <span className="hidden sm:inline">{t.label}</span>
            </button>
          ))}
        </div>

        {/* Input area */}
        {inputType === 'text' ? (
          <Textarea
            placeholder="Enter text to analyze for moderation..."
            value={text}
            onChange={e => setText(e.target.value)}
            className="min-h-[140px] rounded-xl bg-muted/30 border-border/50 font-body resize-none focus:ring-2 focus:ring-primary/30"
          />
        ) : (
          <label className="flex flex-col items-center justify-center h-36 border-2 border-dashed border-border/50 rounded-xl cursor-pointer hover:border-primary/50 transition-colors bg-muted/20">
            <input type="file" className="hidden" onChange={handleFileChange} accept={inputType === 'audio' ? 'audio/*' : inputType === 'image' ? 'image/*' : 'video/*'} />
            {fileName ? (
              <p className="text-sm font-body text-foreground font-medium">{fileName}</p>
            ) : (
              <>
                {inputType === 'audio' && <Mic className="w-8 h-8 text-muted-foreground mb-2" />}
                {inputType === 'image' && <Image className="w-8 h-8 text-muted-foreground mb-2" />}
                {inputType === 'video' && <Video className="w-8 h-8 text-muted-foreground mb-2" />}
                <p className="text-sm text-muted-foreground font-body">Click to upload {inputType}</p>
              </>
            )}
          </label>
        )}

        <Button
          variant="gradient"
          className="w-full h-12 rounded-xl text-base font-body font-semibold"
          onClick={handleSubmit}
          disabled={analyzing || (!text.trim() && !fileName)}
        >
          {analyzing ? (
            <>
              <Loader2 className="w-5 h-5 animate-spin" />
              Analyzing...
            </>
          ) : (
            <>
              <Send className="w-5 h-5" />
              Analyze Content
            </>
          )}
        </Button>
      </div>

      {/* Analyzing animation */}
      {analyzing && (
        <div className="glass-card rounded-2xl p-10 flex flex-col items-center gap-4">
          <div className="w-16 h-16 rounded-full gradient-primary animate-pulse-glow flex items-center justify-center">
            <Loader2 className="w-8 h-8 text-primary-foreground animate-spin" />
          </div>
          <p className="font-body text-muted-foreground">Analyzing your content...</p>
        </div>
      )}

      {/* Results */}
      {result && !analyzing && (
        <div className="space-y-5 animate-fade-in">
          {/* Decision Banner */}
          {(() => {
            const cfg = decisionConfig[result.decision];
            const Icon = cfg.icon;
            return (
              <div className={cn('rounded-2xl border p-6 flex flex-col sm:flex-row items-center gap-4', cfg.bg)}>
                <Icon className={cn('w-12 h-12', cfg.text)} />
                <div className="text-center sm:text-left">
                  <h2 className={cn('text-2xl font-heading tracking-wide', cfg.text)}>{cfg.label}</h2>
                  {result.decision === 'blocked' && result.reasons.length > 0 && (
                    <p className="text-sm font-body mt-1 text-muted-foreground">
                      Flagged for: {result.reasons.join(', ')}
                    </p>
                  )}
                  {result.decision === 'safe' && (
                    <p className="text-sm font-body mt-1 text-muted-foreground">
                      We appreciate your efforts! Keep going. 🎉
                    </p>
                  )}
                </div>
                <div className="sm:ml-auto text-center">
                  <p className={cn('text-4xl font-heading', cfg.text)}>{result.averageScore}%</p>
                  <p className="text-xs text-muted-foreground font-body">Avg Score</p>
                </div>
              </div>
            );
          })()}

          {/* Processed text */}
          <div className="glass-card rounded-2xl p-6">
            <h3 className="text-xl font-heading mb-2 tracking-wide">PROCESSED TEXT</h3>
            <p className="text-sm font-body text-muted-foreground bg-muted/50 p-4 rounded-xl">{result.inputText}</p>
            {result.language && (
              <p className="text-xs text-muted-foreground font-body mt-3">Detected Language: <span className="font-semibold text-foreground">{result.language}</span></p>
            )}
          </div>

          {/* Scores */}
          <div className="glass-card rounded-2xl p-6">
            <h3 className="text-xl font-heading mb-5 tracking-wide">MODERATION SCORES</h3>
            <div className="space-y-4">
              {(Object.keys(result.scores) as (keyof ModerationScores)[]).map(key => (
                <ScoreBar
                  key={key}
                  label={CATEGORY_LABELS[key]}
                  score={result.scores[key]}
                  icon={categoryIcons[key]}
                />
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default Moderation;