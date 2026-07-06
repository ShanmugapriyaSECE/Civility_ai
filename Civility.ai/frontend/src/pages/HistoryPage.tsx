import { useMemo } from 'react';
import { getHistory } from '@/lib/store';
import { ShieldAlert, ShieldCheck, Clock } from 'lucide-react';
import { cn } from '@/lib/utils';

const decisionBadge = {
  blocked: { icon: ShieldAlert, label: 'Blocked', className: 'bg-destructive/10 text-destructive' },
  review: { icon: Clock, label: 'Under Review', className: 'bg-warning/10 text-warning' },
  safe: { icon: ShieldCheck, label: 'Safe', className: 'bg-success/10 text-success' },
};

const HistoryPage = () => {
  const history = useMemo(() => getHistory(), []);

  return (
    <div className="space-y-6 animate-fade-in">
      <div>
        <h1 className="text-4xl font-heading tracking-wide">HISTORY</h1>
        <p className="text-muted-foreground font-body text-sm">Past moderation records</p>
      </div>

      {history.length === 0 ? (
        <div className="glass-card rounded-2xl p-12 text-center">
          <p className="text-muted-foreground font-body">No moderation history yet. Analyze some content to get started!</p>
        </div>
      ) : (
        <div className="space-y-3">
          {history.map(record => {
            const badge = decisionBadge[record.decision];
            const Icon = badge.icon;
            return (
              <div key={record.id} className="glass-card rounded-2xl p-5 hover:shadow-xl transition-shadow">
                <div className="flex flex-col sm:flex-row sm:items-center gap-3">
                  <div className="flex-1 min-w-0">
                    <p className="text-sm font-body truncate">{record.inputText}</p>
                    <div className="flex items-center gap-3 mt-2">
                      <span className="text-xs text-muted-foreground font-body uppercase tracking-wide">{record.inputType}</span>
                      <span className="text-xs text-muted-foreground font-body">
                        {new Date(record.timestamp).toLocaleString()}
                      </span>
                    </div>
                  </div>
                  <div className="flex items-center gap-3 flex-shrink-0">
                    <span className="text-lg font-heading tabular-nums">{record.averageScore}%</span>
                    <div className={cn('flex items-center gap-1.5 px-3 py-1.5 rounded-full text-xs font-body font-semibold', badge.className)}>
                      <Icon className="w-3.5 h-3.5" />
                      {badge.label}
                    </div>
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
};

export default HistoryPage;