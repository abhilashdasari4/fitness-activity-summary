import React, { useRef } from 'react';
import { Download } from 'lucide-react';
import { FitnessSummary } from '../utils/fitnessLogic';

export type ChartKey =
  | 'daily_steps'
  | 'weekly_duration'
  | 'monthly_walking'
  | 'calories_burned'
  | 'activity_pie'
  | 'daily_comparison';

const PIE_COLORS = ['#1D6FE8', '#16A34A', '#0D9488', '#F59E0B', '#6366F1', '#64748B'];

export function DashboardWeeklyChart({ summary }: { summary: FitnessSummary }) {
  const weekly = summary.weeklyPerformance.slice(-6);
  if (weekly.length === 0) {
    return (
      <div className="h-56 flex items-center justify-center bg-slate-50 rounded-lg border border-slate-200 text-sm text-slate-500">
        Add activities to see your weekly exercise chart.
      </div>
    );
  }
  const maxVal = Math.max(...weekly.map((w) => w.durationMinutes), 10);
  const chartH = 180;
  const chartW = 480;
  const padL = 44;
  const padB = 34;
  const padT = 18;
  const plotW = chartW - padL - 16;
  const plotH = chartH - padB - padT;
  const barSlot = plotW / weekly.length;
  const barW = Math.min(48, barSlot * 0.56);

  return (
    <svg
      viewBox={`0 0 ${chartW} ${chartH}`}
      className="w-full h-56"
      role="img"
      aria-label="Weekly exercise duration chart"
      data-testid="dashboard-weekly-chart"
    >
      {[0, 0.5, 1].map((t) => {
        const y = padT + plotH * (1 - t);
        const label = Math.round(maxVal * t);
        return (
          <g key={t}>
            <line x1={padL} y1={y} x2={chartW - 12} y2={y} stroke="#E2E8F0" strokeDasharray="3 3" />
            <text x={padL - 8} y={y + 4} textAnchor="end" fontSize="10" fill="#64748B">
              {label}m
            </text>
          </g>
        );
      })}
      {weekly.map((w, idx) => {
        const h = (w.durationMinutes / maxVal) * plotH;
        const x = padL + idx * barSlot + (barSlot - barW) / 2;
        const y = padT + plotH - h;
        return (
          <g key={w.week}>
            <rect x={x} y={y} width={barW} height={Math.max(h, 2)} rx={4} fill="#1D6FE8" />
            <text x={x + barW / 2} y={y - 5} textAnchor="middle" fontSize="10" fontWeight="600" fill="#1E293B">
              {Math.round(w.durationMinutes)}m
            </text>
            <text x={x + barW / 2} y={chartH - 12} textAnchor="middle" fontSize="10" fill="#475569">
              {w.week}
            </text>
          </g>
        );
      })}
    </svg>
  );
}

export function ChartsView({
  summary,
  activeChart,
  onSelectChart,
}: {
  summary: FitnessSummary;
  activeChart: ChartKey;
  onSelectChart: (key: ChartKey) => void;
}) {
  const svgContainerRef = useRef<HTMLDivElement>(null);

  const chartTabs: Array<{ key: ChartKey; label: string }> = [
    { key: 'daily_steps', label: '1. Daily Steps' },
    { key: 'weekly_duration', label: '2. Weekly Duration' },
    { key: 'monthly_walking', label: '3. Monthly Walking' },
    { key: 'calories_burned', label: '4. Calories Burned' },
    { key: 'activity_pie', label: '5. Activity Pie' },
    { key: 'daily_comparison', label: '6. Daily Comparison' },
  ];

  const handleDownloadSvg = () => {
    const svg = svgContainerRef.current?.querySelector('svg');
    if (!svg) return;
    const serializer = new XMLSerializer();
    const source = serializer.serializeToString(svg);
    const blob = new Blob([source], { type: 'image/svg+xml;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `${activeChart}.svg`;
    link.click();
    URL.revokeObjectURL(url);
  };

  const renderActiveChart = () => {
    if (summary.totalActivities === 0) {
      return (
        <div className="h-80 flex items-center justify-center bg-slate-50 rounded-lg border border-slate-200 text-sm text-slate-500">
          No activity records available yet. Add or import activities to view charts.
        </div>
      );
    }

    const W = 760;
    const H = 340;
    const padL = 62;
    const padR = 54;
    const padT = 36;
    const padB = 56;
    const plotW = W - padL - padR;
    const plotH = H - padT - padB;

    if (activeChart === 'daily_steps') {
      const days = summary.dailyTotals.slice(-14);
      const maxVal = Math.max(...days.map((d) => d.steps), 100);
      const slot = plotW / days.length;
      const bw = Math.min(36, slot * 0.6);
      return (
        <svg viewBox={`0 0 ${W} ${H}`} className="w-full h-80" role="img" aria-label="Daily steps chart">
          <text x={W / 2} y={20} textAnchor="middle" fontSize="14" fontWeight="700" fill="#0F172A">
            Daily Steps (Recent Active Days)
          </text>
          {[0, 0.25, 0.5, 0.75, 1].map((t) => {
            const y = padT + plotH * (1 - t);
            return (
              <g key={t}>
                <line x1={padL} y1={y} x2={W - padR} y2={y} stroke="#E2E8F0" strokeDasharray="3 3" />
                <text x={padL - 8} y={y + 4} textAnchor="end" fontSize="10" fill="#64748B">
                  {Math.round(maxVal * t).toLocaleString()}
                </text>
              </g>
            );
          })}
          {days.map((d, i) => {
            const h = (d.steps / maxVal) * plotH;
            const x = padL + i * slot + (slot - bw) / 2;
            const y = padT + plotH - h;
            return (
              <g key={d.date}>
                <rect x={x} y={y} width={bw} height={Math.max(h, 2)} rx={3} fill="#1D6FE8" />
                {d.steps > 0 && (
                  <text x={x + bw / 2} y={y - 5} textAnchor="middle" fontSize="9.5" fill="#1E293B">
                    {d.steps.toLocaleString()}
                  </text>
                )}
                <text x={x + bw / 2} y={H - 28} textAnchor="middle" fontSize="9.5" fill="#475569">
                  {d.date.slice(5)}
                </text>
              </g>
            );
          })}
        </svg>
      );
    }

    if (activeChart === 'weekly_duration') {
      const weeks = summary.weeklyPerformance;
      const maxVal = Math.max(...weeks.map((w) => w.durationMinutes), 10);
      const slot = plotW / weeks.length;
      const bw = Math.min(54, slot * 0.55);
      return (
        <svg viewBox={`0 0 ${W} ${H}`} className="w-full h-80" role="img" aria-label="Weekly exercise duration chart">
          <text x={W / 2} y={20} textAnchor="middle" fontSize="14" fontWeight="700" fill="#0F172A">
            Weekly Exercise Duration (Minutes)
          </text>
          {[0, 0.25, 0.5, 0.75, 1].map((t) => {
            const y = padT + plotH * (1 - t);
            return (
              <g key={t}>
                <line x1={padL} y1={y} x2={W - padR} y2={y} stroke="#E2E8F0" strokeDasharray="3 3" />
                <text x={padL - 8} y={y + 4} textAnchor="end" fontSize="10" fill="#64748B">
                  {Math.round(maxVal * t)}m
                </text>
              </g>
            );
          })}
          {weeks.map((w, i) => {
            const h = (w.durationMinutes / maxVal) * plotH;
            const x = padL + i * slot + (slot - bw) / 2;
            const y = padT + plotH - h;
            return (
              <g key={w.week}>
                <rect x={x} y={y} width={bw} height={Math.max(h, 2)} rx={4} fill="#16A34A" />
                <text x={x + bw / 2} y={y - 6} textAnchor="middle" fontSize="10.5" fontWeight="600" fill="#1E293B">
                  {Math.round(w.durationMinutes)}m
                </text>
                <text x={x + bw / 2} y={H - 26} textAnchor="middle" fontSize="10" fill="#475569">
                  {w.week}
                </text>
              </g>
            );
          })}
        </svg>
      );
    }

    if (activeChart === 'monthly_walking') {
      const months = summary.monthlyPerformance;
      const maxVal = Math.max(...months.map((m) => m.walkingDistanceKm), 1);
      const slot = plotW / months.length;
      const bw = Math.min(72, slot * 0.45);
      return (
        <svg viewBox={`0 0 ${W} ${H}`} className="w-full h-80" role="img" aria-label="Monthly walking distance chart">
          <text x={W / 2} y={20} textAnchor="middle" fontSize="14" fontWeight="700" fill="#0F172A">
            Monthly Walking Distance (km)
          </text>
          {[0, 0.25, 0.5, 0.75, 1].map((t) => {
            const y = padT + plotH * (1 - t);
            return (
              <g key={t}>
                <line x1={padL} y1={y} x2={W - padR} y2={y} stroke="#E2E8F0" strokeDasharray="3 3" />
                <text x={padL - 8} y={y + 4} textAnchor="end" fontSize="10" fill="#64748B">
                  {(maxVal * t).toFixed(1)}
                </text>
              </g>
            );
          })}
          {months.map((m, i) => {
            const h = (m.walkingDistanceKm / maxVal) * plotH;
            const x = padL + i * slot + (slot - bw) / 2;
            const y = padT + plotH - h;
            return (
              <g key={m.month}>
                <rect x={x} y={y} width={bw} height={Math.max(h, 2)} rx={4} fill="#0D9488" />
                <text x={x + bw / 2} y={y - 6} textAnchor="middle" fontSize="11" fontWeight="600" fill="#1E293B">
                  {m.walkingDistanceKm.toFixed(1)} km
                </text>
                <text x={x + bw / 2} y={H - 26} textAnchor="middle" fontSize="10.5" fill="#475569">
                  {m.month}
                </text>
              </g>
            );
          })}
        </svg>
      );
    }

    if (activeChart === 'calories_burned') {
      const days = summary.dailyTotals.slice(-14);
      const maxVal = Math.max(...days.map((d) => d.calories), 10);
      const stepX = days.length > 1 ? plotW / (days.length - 1) : plotW / 2;
      const points = days.map((d, i) => {
        const x = days.length > 1 ? padL + i * stepX : padL + plotW / 2;
        const y = padT + plotH - (d.calories / maxVal) * plotH;
        return { x, y, d };
      });
      const polyPoints = points.map((p) => `${p.x},${p.y}`).join(' ');
      const areaPoints = `${points[0].x},${padT + plotH} ${polyPoints} ${points[points.length - 1].x},${padT + plotH}`;

      return (
        <svg viewBox={`0 0 ${W} ${H}`} className="w-full h-80" role="img" aria-label="Calories burned chart">
          <text x={W / 2} y={20} textAnchor="middle" fontSize="14" fontWeight="700" fill="#0F172A">
            Daily Calories Burned (Personal Estimates)
          </text>
          {[0, 0.25, 0.5, 0.75, 1].map((t) => {
            const y = padT + plotH * (1 - t);
            return (
              <g key={t}>
                <line x1={padL} y1={y} x2={W - padR} y2={y} stroke="#E2E8F0" strokeDasharray="3 3" />
                <text x={padL - 8} y={y + 4} textAnchor="end" fontSize="10" fill="#64748B">
                  {Math.round(maxVal * t)}
                </text>
              </g>
            );
          })}
          <polygon points={areaPoints} fill="#EA580C" fillOpacity="0.14" />
          <polyline fill="none" stroke="#EA580C" strokeWidth="2.5" points={polyPoints} />
          {points.map(({ x, y, d }) => (
            <g key={d.date}>
              <circle cx={x} cy={y} r={4.5} fill="#EA580C" stroke="#FFFFFF" strokeWidth="1.5" />
              <text x={x} y={H - 26} textAnchor="middle" fontSize="9.5" fill="#475569">
                {d.date.slice(5)}
              </text>
            </g>
          ))}
        </svg>
      );
    }

    if (activeChart === 'activity_pie') {
      const entries = Object.entries(summary.activityTypeCounts);
      const total = entries.reduce((acc, [, v]) => acc + v, 0);
      const cx = 250;
      const cy = 175;
      const r = 112;
      let startAngle = -Math.PI / 2;

      return (
        <svg viewBox={`0 0 ${W} ${H}`} className="w-full h-80" role="img" aria-label="Activity type distribution pie chart">
          <text x={W / 2} y={22} textAnchor="middle" fontSize="14" fontWeight="700" fill="#0F172A">
            Activity Type Distribution
          </text>
          {entries.map(([label, count], idx) => {
            const angle = (count / total) * Math.PI * 2;
            const endAngle = startAngle + angle;
            const x1 = cx + r * Math.cos(startAngle);
            const y1 = cy + r * Math.sin(startAngle);
            const x2 = cx + r * Math.cos(endAngle);
            const y2 = cy + r * Math.sin(endAngle);
            const largeArc = angle > Math.PI ? 1 : 0;
            const pathData =
              entries.length === 1
                ? `M ${cx} ${cy - r} A ${r} ${r} 0 1 1 ${cx - 0.01} ${cy - r} Z`
                : `M ${cx} ${cy} L ${x1} ${y1} A ${r} ${r} 0 ${largeArc} 1 ${x2} ${y2} Z`;
            const mid = startAngle + angle / 2;
            const lx = cx + r * 0.65 * Math.cos(mid);
            const ly = cy + r * 0.65 * Math.sin(mid);
            const pct = ((count / total) * 100).toFixed(1);
            startAngle = endAngle;
            const color = PIE_COLORS[idx % PIE_COLORS.length];

            return (
              <g key={label}>
                <path d={pathData} fill={color} stroke="#FFFFFF" strokeWidth="2" />
                {Number(pct) >= 7 && (
                  <text x={lx} y={ly + 4} textAnchor="middle" fontSize="10.5" fontWeight="700" fill="#FFFFFF">
                    {pct}%
                  </text>
                )}
                <rect x={440} y={84 + idx * 32} width={14} height={14} rx={3} fill={color} />
                <text x={462} y={96 + idx * 32} fontSize="12" fill="#1E293B" fontWeight="500">
                  {label} — {count} session{count === 1 ? '' : 's'} ({pct}%)
                </text>
              </g>
            );
          })}
        </svg>
      );
    }

    // daily_comparison
    const days = summary.dailyTotals.slice(-10);
    const maxDur = Math.max(...days.map((d) => d.durationMinutes), 10);
    const maxCal = Math.max(...days.map((d) => d.calories), 10);
    const slot = plotW / days.length;
    const bw = Math.min(20, slot * 0.34);

    return (
      <svg viewBox={`0 0 ${W} ${H}`} className="w-full h-80" role="img" aria-label="Daily activity comparison chart">
        <text x={W / 2} y={20} textAnchor="middle" fontSize="14" fontWeight="700" fill="#0F172A">
          Daily Comparison: Duration (min) vs Calories (kcal)
        </text>
        <rect x={padL} y={30} width={12} height={10} rx={2} fill="#1D6FE8" />
        <text x={padL + 18} y={39} fontSize="10.5" fill="#1E293B">Duration (min)</text>
        <rect x={padL + 115} y={30} width={12} height={10} rx={2} fill="#16A34A" />
        <text x={padL + 133} y={39} fontSize="10.5" fill="#1E293B">Calories (kcal)</text>
        {[0, 0.5, 1].map((t) => {
          const y = padT + 14 + (plotH - 14) * (1 - t);
          return (
            <g key={t}>
              <line x1={padL} y1={y} x2={W - padR} y2={y} stroke="#E2E8F0" strokeDasharray="3 3" />
              <text x={padL - 8} y={y + 4} textAnchor="end" fontSize="10" fill="#1D6FE8">
                {Math.round(maxDur * t)}m
              </text>
              <text x={W - padR + 8} y={y + 4} textAnchor="start" fontSize="10" fill="#16A34A">
                {Math.round(maxCal * t)}
              </text>
            </g>
          );
        })}
        {days.map((d, i) => {
          const innerH = plotH - 14;
          const h1 = (d.durationMinutes / maxDur) * innerH;
          const h2 = (d.calories / maxCal) * innerH;
          const centerX = padL + i * slot + slot / 2;
          return (
            <g key={d.date}>
              <rect x={centerX - bw - 1.5} y={padT + 14 + innerH - h1} width={bw} height={Math.max(h1, 2)} rx={2} fill="#1D6FE8" />
              <rect x={centerX + 1.5} y={padT + 14 + innerH - h2} width={bw} height={Math.max(h2, 2)} rx={2} fill="#16A34A" />
              <text x={centerX} y={H - 26} textAnchor="middle" fontSize="9.5" fill="#475569">
                {d.date.slice(5)}
              </text>
            </g>
          );
        })}
      </svg>
    );
  };

  return (
    <div className="space-y-4">
      <div className="bg-white border border-slate-200 rounded-xl p-4 flex flex-wrap items-center justify-between gap-3">
        <div className="flex flex-wrap items-center gap-1.5">
          {chartTabs.map((tab) => (
            <button
              key={tab.key}
              type="button"
              aria-pressed={activeChart === tab.key}
              onClick={() => onSelectChart(tab.key)}
              className={`px-3 py-2 rounded-lg text-xs font-semibold whitespace-nowrap shrink-0 cursor-pointer ${
                activeChart === tab.key
                  ? 'bg-[#1D6FE8] text-white'
                  : 'bg-slate-100 text-slate-700 hover:bg-slate-200'
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>
        <button
          type="button"
          onClick={handleDownloadSvg}
          className="inline-flex items-center gap-2 px-3.5 py-2 rounded-lg bg-[#16A34A] hover:bg-[#15803D] text-white text-xs font-semibold whitespace-nowrap shrink-0 cursor-pointer"
        >
          <Download className="w-3.5 h-3.5" />
          Download Chart SVG
        </button>
      </div>

      <div ref={svgContainerRef} className="bg-white border border-slate-200 rounded-xl p-5" data-testid="active-chart-panel">
        {renderActiveChart()}
      </div>
    </div>
  );
}
