import { useMemo } from 'react';
import { getAnalytics, getHistory } from '@/lib/store';
import { CATEGORY_LABELS, ModerationScores } from '@/lib/moderation';
import { ShieldCheck, ShieldAlert, ShieldQuestion, BarChart3 } from 'lucide-react';
import { PieChart, Pie, Cell, BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer } from 'recharts';

const Dashboard = () => {
  const analytics = useMemo(() => getAnalytics(), []);
  const history = useMemo(() => getHistory(), []);

  const pieData = [
    { name: 'Safe', value: analytics.safe || 1, color: 'hsl(142, 71%, 45%)' },
    { name: 'Blocked', value: analytics.blocked || 1, color: 'hsl(0, 84%, 60%)' },
    { name: 'Under Review', value: analytics.review || 1, color: 'hsl(32, 95%, 55%)' },
  ];

  const categoryData = useMemo(() => {
    if (history.length === 0) {
      return [];
    }
    return (Object.keys(CATEGORY_LABELS) as (keyof ModerationScores)[]).map(key => ({
      name: CATEGORY_LABELS[key],
      avg: Math.round(history.reduce((sum, r) => sum + r.scores[key], 0) / history.length),
    }));
  }, [history]);

  const stats = [
    { label: 'Total Processed', value: analytics.total, icon: BarChart3, color: 'bg-primary/10 text-primary' },
    { label: 'Safe Content', value: analytics.safe, icon: ShieldCheck, color: 'bg-success/10 text-success' },
    { label: 'Blocked', value: analytics.blocked, icon: ShieldAlert, color: 'bg-destructive/10 text-destructive' },
    { label: 'Under Review', value: analytics.review, icon: ShieldQuestion, color: 'bg-warning/10 text-warning' },
  ];

  return (
    <div className="space-y-6 animate-fade-in">
      <div>
        <h1 className="text-4xl font-heading tracking-wide">DASHBOARD</h1>
        <p className="text-muted-foreground font-body text-sm">Overview of moderation activity</p>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {stats.map(s => (
          <div key={s.label} className="glass-card rounded-2xl p-5 hover:shadow-xl transition-shadow">
            <div className="flex items-center justify-between mb-3">
              <div className={`w-10 h-10 rounded-xl flex items-center justify-center ${s.color}`}>
                <s.icon className="w-5 h-5" />
              </div>
            </div>
            <p className="text-3xl font-heading">{s.value}</p>
            <p className="text-xs text-muted-foreground font-body mt-1">{s.label}</p>
          </div>
        ))}
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="glass-card rounded-2xl p-6">
          <h3 className="text-xl font-heading mb-4 tracking-wide">CONTENT DISTRIBUTION</h3>
          <ResponsiveContainer width="100%" height={250}>
            <PieChart>
              <Pie data={pieData} cx="50%" cy="50%" innerRadius={60} outerRadius={100} dataKey="value" stroke="none">
                {pieData.map((entry, i) => (
                  <Cell key={i} fill={entry.color} />
                ))}
              </Pie>
              <Tooltip contentStyle={{ borderRadius: '12px', border: 'none', boxShadow: '0 4px 20px rgba(0,0,0,0.1)', fontFamily: 'Montserrat' }} />
            </PieChart>
          </ResponsiveContainer>
          <div className="flex justify-center gap-6 mt-2">
            {pieData.map(d => (
              <div key={d.name} className="flex items-center gap-2 text-xs font-body">
                <div className="w-3 h-3 rounded-full" style={{ backgroundColor: d.color }} />
                {d.name}
              </div>
            ))}
          </div>
        </div>

        <div className="glass-card rounded-2xl p-6">
          <h3 className="text-xl font-heading mb-4 tracking-wide">CATEGORY BREAKDOWN</h3>
          {categoryData.length === 0 ? (
            <div className="flex items-center justify-center h-[280px] text-muted-foreground font-body text-sm">No data yet — analyze content first</div>
          ) : (
            <ResponsiveContainer width="100%" height={280}>
              <BarChart data={categoryData} barSize={24}>
                <XAxis dataKey="name" tick={{ fontSize: 9, fontFamily: 'Montserrat' }} axisLine={false} tickLine={false} interval={0} angle={-20} textAnchor="end" height={50} />
                <YAxis tick={{ fontSize: 10, fontFamily: 'Montserrat' }} axisLine={false} tickLine={false} />
                <Tooltip contentStyle={{ borderRadius: '12px', border: 'none', boxShadow: '0 4px 20px rgba(0,0,0,0.1)', fontFamily: 'Montserrat' }} />
                <Bar dataKey="avg" fill="url(#barGradient)" radius={[8, 8, 0, 0]} />
                <defs>
                  <linearGradient id="barGradient" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%" stopColor="hsl(253, 91%, 64%)" />
                    <stop offset="100%" stopColor="hsl(195, 100%, 50%)" />
                  </linearGradient>
                </defs>
              </BarChart>
            </ResponsiveContainer>
          )}
        </div>
      </div>
    </div>
  );
};

export default Dashboard;