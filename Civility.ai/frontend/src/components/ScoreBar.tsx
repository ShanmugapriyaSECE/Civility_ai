import { cn } from '@/lib/utils';

interface ScoreBarProps {
  label: string;
  score: number;
  icon?: React.ReactNode;
}

export function ScoreBar({ label, score, icon }: ScoreBarProps) {
  const getColor = (s: number) => {
    if (s >= 60) return 'bg-destructive';
    if (s >= 30) return 'bg-warning';
    return 'bg-success';
  };

  const getTextColor = (s: number) => {
    if (s >= 60) return 'text-destructive';
    if (s >= 30) return 'text-warning';
    return 'text-success';
  };

  return (
    <div className="space-y-1.5">
      <div className="flex items-center justify-between text-sm font-body">
        <div className="flex items-center gap-2">
          {icon}
          <span className="font-medium">{label}</span>
        </div>
        <span className={cn('font-semibold tabular-nums', getTextColor(score))}>{score}%</span>
      </div>
      <div className="h-2.5 bg-muted rounded-full overflow-hidden">
        <div
          className={cn('h-full rounded-full transition-all duration-1000 ease-out', getColor(score))}
          style={{ width: `${score}%` }}
        />
      </div>
    </div>
  );
}