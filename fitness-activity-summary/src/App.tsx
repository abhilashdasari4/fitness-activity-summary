import React, { useEffect, useMemo, useState } from 'react';
import {
  Activity,
  BarChart3,
  CheckCircle2,
  Download,
  FileText,
  Home,
  LineChart,
  List,
  Menu,
  PlusCircle,
  Search,
  Terminal,
  Trash2,
  Upload,
  X,
} from 'lucide-react';
import {
  ActivityRecord,
  INITIAL_SAMPLE_ACTIVITIES,
  SAMPLE_IMPORT_CSV_TEXT,
  VALID_ACTIVITY_TYPES,
} from './data/sampleActivities';
import {
  buildReportContent,
  calculateSummary,
  DISCLAIMER_TEXT,
  generateInsights,
  generateNextId,
  parseCsvImport,
  searchActivities,
  validateActivityInput,
} from './utils/fitnessLogic';
import { ChartKey, ChartsView, DashboardWeeklyChart } from './components/ChartsView';
import { PythonGuideView } from './components/PythonGuideView';

type ScreenKey =
  | 'dashboard'
  | 'add'
  | 'view'
  | 'search'
  | 'analytics'
  | 'charts'
  | 'reports'
  | 'import'
  | 'python';

const STORAGE_KEY = 'fitness_activity_summary_records_v1';

export default function App() {
  const [activities, setActivities] = useState<ActivityRecord[]>(() => {
    try {
      const saved = localStorage.getItem(STORAGE_KEY);
      if (saved) {
        const parsed = JSON.parse(saved);
        if (Array.isArray(parsed)) return parsed;
      }
    } catch {
      // Fallback safely to initial sample data
    }
    return INITIAL_SAMPLE_ACTIVITIES;
  });

  const [screen, setScreen] = useState<ScreenKey>('dashboard');
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [activeChart, setActiveChart] = useState<ChartKey>('daily_steps');
  const [selectedDetails, setSelectedDetails] = useState<ActivityRecord | null>(null);
  const [deleteTarget, setDeleteTarget] = useState<ActivityRecord | null>(null);
  const [bannerNotice, setBannerNotice] = useState<string | null>(null);

  // Add Activity Form State
  const [formDate, setFormDate] = useState(() => new Date().toISOString().slice(0, 10));
  const [formType, setFormType] = useState<string>('Walking');
  const [formDuration, setFormDuration] = useState('');
  const [formDistance, setFormDistance] = useState('');
  const [formSteps, setFormSteps] = useState('');
  const [formCalories, setFormCalories] = useState('');
  const [formNotes, setFormNotes] = useState('');
  const [formErrors, setFormErrors] = useState<string[]>([]);
  const [pendingWarnings, setPendingWarnings] = useState<{
    warnings: string[];
    record: ActivityRecord;
  } | null>(null);

  // Search & Filter State
  const [searchId, setSearchId] = useState('');
  const [searchType, setSearchType] = useState('All');
  const [searchExactDate, setSearchExactDate] = useState('');
  const [searchStartDate, setSearchStartDate] = useState('');
  const [searchEndDate, setSearchEndDate] = useState('');
  const [sortBy, setSortBy] = useState<'date' | 'duration' | 'distance' | 'calories' | 'steps'>('date');
  const [sortOrder, setSortOrder] = useState<'desc' | 'asc'>('desc');

  // Reports State
  const [reportFormat, setReportFormat] = useState<'markdown' | 'csv' | 'json' | 'txt'>('markdown');
  const [reportStartDate, setReportStartDate] = useState('');
  const [reportEndDate, setReportEndDate] = useState('');

  // Import CSV State
  const [importResult, setImportResult] = useState<{
    filename: string;
    importedCount: number;
    rejectedRows: Array<{ rowNumber: number; activityId: string; reason: string }>;
    warnings: string[];
    error: string;
  } | null>(null);

  useEffect(() => {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(activities));
    } catch {
      // Ignore storage quota errors cleanly
    }
  }, [activities]);

  const summary = useMemo(() => calculateSummary(activities), [activities]);
  const insights = useMemo(() => generateInsights(summary), [summary]);
  const nextAutoId = useMemo(() => generateNextId(activities), [activities]);

  const sortedAllActivities = useMemo(
    () => searchActivities(activities, { sortBy: 'date', descending: true }),
    [activities]
  );

  const filteredSearchResults = useMemo(
    () =>
      searchActivities(activities, {
        activityId: searchId,
        activityType: searchType,
        exactDate: searchExactDate,
        startDate: searchStartDate,
        endDate: searchEndDate,
        sortBy,
        descending: sortOrder === 'desc',
      }),
    [activities, searchId, searchType, searchExactDate, searchStartDate, searchEndDate, sortBy, sortOrder]
  );

  const reportOutput = useMemo(
    () => buildReportContent(activities, reportFormat, reportStartDate, reportEndDate),
    [activities, reportFormat, reportStartDate, reportEndDate]
  );

  const sampleCount = activities.filter((a) => a.is_sample).length;
  const userCount = activities.length - sampleCount;
  const todayFormatted = new Date().toLocaleDateString('en-US', {
    weekday: 'short',
    year: 'numeric',
    month: 'short',
    day: 'numeric',
  });

  const navItems: Array<{ key: ScreenKey; label: string; icon: React.ReactNode }> = [
    { key: 'dashboard', label: 'Dashboard', icon: <Home className="w-4 h-4" /> },
    { key: 'add', label: 'Add Activity', icon: <PlusCircle className="w-4 h-4" /> },
    { key: 'view', label: 'View Activities', icon: <List className="w-4 h-4" /> },
    { key: 'search', label: 'Search & Filter', icon: <Search className="w-4 h-4" /> },
    { key: 'analytics', label: 'Fitness Analytics', icon: <BarChart3 className="w-4 h-4" /> },
    { key: 'charts', label: 'Charts & Visuals', icon: <LineChart className="w-4 h-4" /> },
    { key: 'reports', label: 'Reports & Export', icon: <FileText className="w-4 h-4" /> },
    { key: 'import', label: 'Import CSV', icon: <Upload className="w-4 h-4" /> },
    { key: 'python', label: 'Python Run Guide', icon: <Terminal className="w-4 h-4" /> },
  ];

  const screenTitles: Record<ScreenKey, string> = {
    dashboard: 'Dashboard Overview',
    add: 'Add New Activity',
    view: 'All Saved Activities',
    search: 'Search & Filter Activities',
    analytics: 'Fitness Analytics & Insights',
    charts: 'Charts & Visualizations',
    reports: 'Reports & Export',
    import: 'Import CSV Dataset',
    python: 'Python Desktop Project & VS Code Guide',
  };

  const resetAddForm = () => {
    setFormDate(new Date().toISOString().slice(0, 10));
    setFormType('Walking');
    setFormDuration('');
    setFormDistance('');
    setFormSteps('');
    setFormCalories('');
    setFormNotes('');
    setFormErrors([]);
    setPendingWarnings(null);
  };

  const commitNewActivity = (record: ActivityRecord) => {
    setActivities((prev) => [...prev, record]);
    resetAddForm();
    setBannerNotice(`Saved activity ${record.activity_id} (${record.activity_type}).`);
  };

  const handleSaveActivitySubmit = (e: React.FormEvent) => {
    e.preventDefault();
    setFormErrors([]);
    setPendingWarnings(null);

    const check = validateActivityInput({
      activity_id: nextAutoId,
      date: formDate,
      activity_type: formType,
      duration_minutes: formDuration,
      distance_km: formDistance,
      steps: formSteps,
      calories: formCalories,
      notes: formNotes,
      is_sample: false,
    });

    if (!check.isValid || !check.cleanedData) {
      setFormErrors(check.errors);
      return;
    }

    if (activities.some((a) => a.activity_id.toLowerCase() === check.cleanedData!.activity_id.toLowerCase())) {
      setFormErrors([`Duplicate Activity ID '${check.cleanedData.activity_id}'.`]);
      return;
    }

    if (check.warnings.length > 0) {
      setPendingWarnings({ warnings: check.warnings, record: check.cleanedData });
      return;
    }

    commitNewActivity(check.cleanedData);
  };

  const handleConfirmDelete = () => {
    if (!deleteTarget) return;
    const removedId = deleteTarget.activity_id;
    setActivities((prev) => prev.filter((a) => a.activity_id !== removedId));
    setDeleteTarget(null);
    setBannerNotice(`Deleted activity ${removedId}.`);
  };

  const handleRunCsvImport = (filename: string, csvText: string) => {
    const res = parseCsvImport(csvText, activities);
    if (!res.success) {
      setImportResult({
        filename,
        importedCount: 0,
        rejectedRows: [],
        warnings: [],
        error: res.error,
      });
      return;
    }

    if (res.imported.length > 0) {
      setActivities((prev) => [...prev, ...res.imported]);
      setBannerNotice(
        `Imported ${res.imported.length} valid record(s) from ${filename} (${res.rejectedRows.length} rejected).`
      );
    }
    setImportResult({
      filename,
      importedCount: res.imported.length,
      rejectedRows: res.rejectedRows,
      warnings: res.warnings,
      error: '',
    });
  };

  const handleCsvFileUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
      handleRunCsvImport(file.name, String(reader.result ?? ''));
    };
    reader.readAsText(file);
    e.target.value = '';
  };

  const handleDownloadReport = () => {
    if (!reportOutput.ok) return;
    const blob = new Blob([reportOutput.content], { type: 'text/plain;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = reportOutput.filename;
    link.click();
    URL.revokeObjectURL(url);
    setBannerNotice(`Downloaded ${reportOutput.filename}.`);
  };

  const handleNavigate = (key: ScreenKey) => {
    setScreen(key);
    setMobileMenuOpen(false);
  };

  return (
    <div className="min-h-screen flex bg-[#F4F7FB] text-slate-900">
      {/* Desktop Sidebar */}
      <aside className="hidden lg:flex lg:w-64 lg:flex-col bg-[#0F2942] text-slate-100 shrink-0">
        <div className="px-5 py-5 border-b border-white/10">
          <div className="flex items-center gap-2.5 font-bold text-base tracking-tight text-white">
            <Activity className="w-5 h-5 text-[#4ADE80]" />
            <span>Fitness Summary</span>
          </div>
          <p className="text-xs text-blue-200/80 mt-1">DataSpark Challenge #34</p>
        </div>

        <nav className="flex-1 px-3 py-4 space-y-1" aria-label="Main navigation">
          {navItems.map((item) => {
            const active = screen === item.key;
            return (
              <button
                key={item.key}
                type="button"
                onClick={() => handleNavigate(item.key)}
                className={`w-full flex items-center gap-3 px-3.5 py-2.5 rounded-lg text-sm font-medium transition-colors whitespace-nowrap cursor-pointer ${
                  active
                    ? 'bg-[#1D6FE8] text-white'
                    : 'text-slate-200 hover:bg-[#183B5E] hover:text-white'
                }`}
              >
                {item.icon}
                <span>{item.label}</span>
              </button>
            );
          })}
        </nav>

        <div className="p-4 m-3 rounded-lg bg-[#133352] text-xs text-slate-300 space-y-1">
          <div className="font-semibold text-white">Offline Python Project</div>
          <div>Saved in fitness_activity_summary/</div>
        </div>
      </aside>

      {/* Mobile Drawer */}
      {mobileMenuOpen && (
        <div className="fixed inset-0 z-50 lg:hidden flex">
          <div
            className="fixed inset-0 bg-slate-900/50"
            onClick={() => setMobileMenuOpen(false)}
            aria-hidden="true"
          />
          <aside className="relative w-64 max-w-[80vw] bg-[#0F2942] text-white flex flex-col h-full z-10">
            <div className="px-5 py-4 flex items-center justify-between border-b border-white/10">
              <span className="font-bold text-sm">Fitness Summary</span>
              <button
                type="button"
                aria-label="Close navigation"
                onClick={() => setMobileMenuOpen(false)}
                className="p-1.5 rounded hover:bg-white/10"
              >
                <X className="w-4 h-4" />
              </button>
            </div>
            <nav className="flex-1 px-3 py-3 space-y-1 overflow-y-auto">
              {navItems.map((item) => (
                <button
                  key={item.key}
                  type="button"
                  onClick={() => handleNavigate(item.key)}
                  className={`w-full flex items-center gap-3 px-3.5 py-2.5 rounded-lg text-sm font-medium ${
                    screen === item.key ? 'bg-[#1D6FE8] text-white' : 'text-slate-200'
                  }`}
                >
                  {item.icon}
                  <span>{item.label}</span>
                </button>
              ))}
            </nav>
          </aside>
        </div>
      )}

      {/* Main Column */}
      <div className="flex-1 flex flex-col min-w-0">
        {/* Top Bar */}
        <header className="bg-white border-b border-slate-200 px-4 sm:px-6 h-16 flex items-center justify-between gap-4 shrink-0">
          <div className="flex items-center gap-3 min-w-0">
            <button
              type="button"
              aria-label="Open menu"
              onClick={() => setMobileMenuOpen(true)}
              className="lg:hidden p-2 rounded-lg border border-slate-200 text-slate-700 hover:bg-slate-50"
            >
              <Menu className="w-4 h-4" />
            </button>
            <h1 className="text-base sm:text-lg font-bold text-slate-900 truncate">
              {screenTitles[screen]}
            </h1>
          </div>

          <div className="flex items-center gap-4 shrink-0">
            <div className="hidden sm:flex items-center gap-2 text-xs text-slate-500 font-mono-num">
              <span>{todayFormatted}</span>
              <span aria-hidden="true">·</span>
              <span>
                {activities.length} records ({userCount} user / {sampleCount} sample)
              </span>
            </div>
            <button
              type="button"
              onClick={() => handleNavigate('add')}
              className="px-3.5 py-2 rounded-lg bg-[#1D6FE8] hover:bg-[#1557B8] text-white text-xs font-semibold whitespace-nowrap shrink-0 cursor-pointer"
            >
              Add Activity
            </button>
          </div>
        </header>

        {/* Main Workspace */}
        <main className="flex-1 p-4 sm:p-6 max-w-7xl w-full mx-auto space-y-5">
          {bannerNotice && (
            <div className="bg-white border border-emerald-200 rounded-xl px-4 py-3 flex items-center justify-between gap-3 text-sm text-emerald-800">
              <div className="flex items-center gap-2">
                <CheckCircle2 className="w-4 h-4 text-[#16A34A] shrink-0" />
                <span>{bannerNotice}</span>
              </div>
              <button
                type="button"
                onClick={() => setBannerNotice(null)}
                className="text-xs font-medium text-emerald-700 hover:underline cursor-pointer"
              >
                Dismiss
              </button>
            </div>
          )}

          {/* SCREEN 1: DASHBOARD */}
          {screen === 'dashboard' && (
            <div className="space-y-5">
              <div className="bg-white border border-slate-200 rounded-xl p-5 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
                <div>
                  <h2 className="text-base font-bold text-slate-900">
                    Welcome to Fitness Activity Summary
                  </h2>
                  <p className="text-sm text-slate-600 mt-1">
                    Interactive preview of your Python desktop dashboard using the 35 pre-loaded sample records.
                    Check <button type="button" onClick={() => handleNavigate('python')} className="text-[#1D6FE8] font-medium hover:underline cursor-pointer">Python Run Guide</button> to run the Tkinter GUI in VS Code.
                  </p>
                </div>
                <div className="flex items-center gap-2.5 shrink-0">
                  <button
                    type="button"
                    onClick={() => handleNavigate('analytics')}
                    className="px-4 py-2 rounded-lg bg-[#16A34A] hover:bg-[#15803D] text-white text-xs font-semibold whitespace-nowrap cursor-pointer"
                  >
                    View Analytics
                  </button>
                </div>
              </div>

              {/* 5 KPI Cards */}
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4">
                <KpiCard
                  label="Total Activities"
                  value={String(summary.totalActivities)}
                  sub={`${summary.activeDaysCount} active days`}
                />
                <KpiCard
                  label="Total Distance"
                  value={`${summary.totalDistanceKm.toFixed(1)} km`}
                  sub={`Walking: ${summary.totalWalkingDistanceKm.toFixed(1)} km`}
                />
                <KpiCard
                  label="Total Duration"
                  value={`${Math.round(summary.totalDurationMinutes).toLocaleString()} min`}
                  sub={`Avg: ${summary.avgDurationMinutes.toFixed(1)} min/session`}
                />
                <KpiCard
                  label="Calories Burned"
                  value={`${Math.round(summary.totalCalories).toLocaleString()} kcal`}
                  sub="Personal estimate"
                />
                <KpiCard
                  label="Total Steps"
                  value={summary.totalSteps.toLocaleString()}
                  sub={`Avg: ${Math.round(summary.avgDailySteps).toLocaleString()}/day`}
                />
              </div>

              {/* Weekly Chart + Recent Records */}
              <div className="grid grid-cols-1 lg:grid-cols-12 gap-5 items-stretch">
                <div className="lg:col-span-5 bg-white border border-slate-200 rounded-xl p-5 flex flex-col">
                  <div className="flex items-center justify-between mb-3">
                    <h3 className="text-sm font-bold text-slate-900">Weekly Exercise Minutes</h3>
                    <button
                      type="button"
                      onClick={() => handleNavigate('charts')}
                      className="text-xs font-semibold text-[#1D6FE8] hover:underline cursor-pointer"
                    >
                      All 6 Charts
                    </button>
                  </div>
                  <div className="flex-1 flex items-center">
                    <DashboardWeeklyChart summary={summary} />
                  </div>
                </div>

                <div className="lg:col-span-7 bg-white border border-slate-200 rounded-xl p-5 flex flex-col">
                  <div className="flex items-center justify-between mb-3">
                    <h3 className="text-sm font-bold text-slate-900">Recent Activity Records</h3>
                    <button
                      type="button"
                      onClick={() => handleNavigate('view')}
                      className="text-xs font-semibold text-[#1D6FE8] hover:underline cursor-pointer"
                    >
                      View All ({activities.length})
                    </button>
                  </div>
                  <div className="overflow-x-auto">
                    <table className="w-full text-left border-collapse text-xs">
                      <thead>
                        <tr className="border-b border-slate-200 text-slate-500">
                          <th className="py-2 pr-3 font-semibold">ID</th>
                          <th className="py-2 pr-3 font-semibold">Date</th>
                          <th className="py-2 pr-3 font-semibold">Type</th>
                          <th className="py-2 pr-3 font-semibold text-right">Min</th>
                          <th className="py-2 pr-3 font-semibold text-right">Km</th>
                          <th className="py-2 pr-3 font-semibold text-right">Steps</th>
                          <th className="py-2 font-semibold text-right">Source</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-slate-100">
                        {sortedAllActivities.slice(0, 7).map((act) => (
                          <tr
                            key={act.activity_id}
                            onClick={() => setSelectedDetails(act)}
                            className="hover:bg-slate-50 cursor-pointer"
                          >
                            <td className="py-2.5 pr-3 font-mono-num font-semibold text-slate-800">{act.activity_id}</td>
                            <td className="py-2.5 pr-3 font-mono-num text-slate-600">{act.date}</td>
                            <td className="py-2.5 pr-3 text-slate-800">{act.activity_type}</td>
                            <td className="py-2.5 pr-3 font-mono-num text-right">{act.duration_minutes}</td>
                            <td className="py-2.5 pr-3 font-mono-num text-right">{act.distance_km.toFixed(1)}</td>
                            <td className="py-2.5 pr-3 font-mono-num text-right">{act.steps.toLocaleString()}</td>
                            <td className="py-2.5 text-right text-slate-500">
                              {act.is_sample ? 'Sample' : 'User'}
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* SCREEN 2: ADD NEW ACTIVITY */}
          {screen === 'add' && (
            <div className="bg-white border border-slate-200 rounded-xl p-6 max-w-3xl">
              <h2 className="text-base font-bold text-slate-900">Record a Walking or Exercise Activity</h2>
              <p className="text-xs text-slate-500 mt-1 mb-5">
                Fields marked with * are mandatory. Distance and steps are optional when not applicable.
              </p>

              <form onSubmit={handleSaveActivitySubmit} className="space-y-4">
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                  <div>
                    <label className="block text-xs font-semibold text-slate-700 mb-1" htmlFor="act-id">
                      Activity ID (Auto-generated)
                    </label>
                    <input
                      id="act-id"
                      type="text"
                      value={nextAutoId}
                      readOnly
                      className="w-full px-3 py-2 text-sm font-mono-num bg-slate-100 border border-slate-200 rounded-lg text-slate-700"
                    />
                  </div>
                  <div>
                    <label className="block text-xs font-semibold text-slate-700 mb-1" htmlFor="act-date">
                      Activity Date * (YYYY-MM-DD)
                    </label>
                    <input
                      id="act-date"
                      type="text"
                      value={formDate}
                      onChange={(e) => setFormDate(e.target.value)}
                      placeholder="YYYY-MM-DD"
                      className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#1D6FE8]"
                    />
                  </div>
                  <div>
                    <label className="block text-xs font-semibold text-slate-700 mb-1" htmlFor="act-type">
                      Activity Type *
                    </label>
                    <select
                      id="act-type"
                      value={formType}
                      onChange={(e) => setFormType(e.target.value)}
                      className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg bg-white focus:outline-none focus:ring-2 focus:ring-[#1D6FE8]"
                    >
                      {VALID_ACTIVITY_TYPES.map((t) => (
                        <option key={t} value={t}>
                          {t}
                        </option>
                      ))}
                    </select>
                  </div>
                  <div>
                    <label className="block text-xs font-semibold text-slate-700 mb-1" htmlFor="act-duration">
                      Duration (minutes) *
                    </label>
                    <input
                      id="act-duration"
                      type="text"
                      value={formDuration}
                      onChange={(e) => setFormDuration(e.target.value)}
                      placeholder="e.g., 45"
                      className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#1D6FE8]"
                    />
                  </div>
                  <div>
                    <label className="block text-xs font-semibold text-slate-700 mb-1" htmlFor="act-distance">
                      Distance (km) — Optional
                    </label>
                    <input
                      id="act-distance"
                      type="text"
                      value={formDistance}
                      onChange={(e) => setFormDistance(e.target.value)}
                      placeholder="e.g., 3.5"
                      className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#1D6FE8]"
                    />
                  </div>
                  <div>
                    <label className="block text-xs font-semibold text-slate-700 mb-1" htmlFor="act-steps">
                      Number of Steps — Optional
                    </label>
                    <input
                      id="act-steps"
                      type="text"
                      value={formSteps}
                      onChange={(e) => setFormSteps(e.target.value)}
                      placeholder="e.g., 4800"
                      className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#1D6FE8]"
                    />
                  </div>
                  <div>
                    <label className="block text-xs font-semibold text-slate-700 mb-1" htmlFor="act-calories">
                      Calories Burned (kcal) *
                    </label>
                    <input
                      id="act-calories"
                      type="text"
                      value={formCalories}
                      onChange={(e) => setFormCalories(e.target.value)}
                      placeholder="e.g., 210"
                      className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#1D6FE8]"
                    />
                  </div>
                </div>

                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1" htmlFor="act-notes">
                    Additional Notes
                  </label>
                  <textarea
                    id="act-notes"
                    rows={3}
                    value={formNotes}
                    onChange={(e) => setFormNotes(e.target.value)}
                    placeholder="Optional workout notes..."
                    className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#1D6FE8]"
                  />
                </div>

                {formErrors.length > 0 && (
                  <div className="p-3.5 rounded-lg bg-red-50 border border-red-200 text-xs text-red-800 space-y-1" role="alert">
                    <div className="font-semibold">Please fix the following validation errors:</div>
                    <ul className="list-disc pl-4 space-y-0.5">
                      {formErrors.map((err) => (
                        <li key={err}>{err}</li>
                      ))}
                    </ul>
                  </div>
                )}

                {pendingWarnings && (
                  <div className="p-4 rounded-lg bg-amber-50 border border-amber-200 text-xs text-amber-900 space-y-2" role="alert">
                    <div className="font-semibold">Unusual Fitness Value Warning</div>
                    <ul className="list-disc pl-4 space-y-0.5">
                      {pendingWarnings.warnings.map((w) => (
                        <li key={w}>{w}</li>
                      ))}
                    </ul>
                    <p className="text-amber-800">{DISCLAIMER_TEXT}</p>
                    <div className="flex items-center gap-2 pt-1">
                      <button
                        type="button"
                        onClick={() => commitNewActivity(pendingWarnings.record)}
                        className="px-3 py-1.5 rounded-lg bg-[#D97706] text-white font-semibold cursor-pointer"
                      >
                        Confirm & Save Anyway
                      </button>
                      <button
                        type="button"
                        onClick={() => setPendingWarnings(null)}
                        className="px-3 py-1.5 rounded-lg bg-white border border-amber-300 text-amber-900 font-medium cursor-pointer"
                      >
                        Cancel & Edit
                      </button>
                    </div>
                  </div>
                )}

                <div className="flex items-center gap-3 pt-2">
                  <button
                    type="submit"
                    className="px-5 py-2.5 rounded-lg bg-[#16A34A] hover:bg-[#15803D] text-white text-sm font-semibold cursor-pointer"
                  >
                    Save Activity
                  </button>
                  <button
                    type="button"
                    onClick={resetAddForm}
                    className="px-4 py-2.5 rounded-lg bg-slate-100 hover:bg-slate-200 text-slate-700 text-sm font-medium cursor-pointer"
                  >
                    Clear Form
                  </button>
                </div>
              </form>
            </div>
          )}

          {/* SCREEN 3: VIEW ALL ACTIVITIES */}
          {screen === 'view' && (
            <div className="bg-white border border-slate-200 rounded-xl p-5 space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div className="text-sm font-semibold text-slate-900">
                  Showing {sortedAllActivities.length} saved activity records
                </div>
                <button
                  type="button"
                  onClick={() => setActivities(INITIAL_SAMPLE_ACTIVITIES)}
                  className="px-3.5 py-2 rounded-lg bg-slate-100 hover:bg-slate-200 text-slate-700 text-xs font-semibold cursor-pointer"
                >
                  Reset to 35 Sample Records
                </button>
              </div>

              {sortedAllActivities.length === 0 ? (
                <div className="py-12 text-center text-sm text-slate-500">
                  No saved activities yet.{' '}
                  <button
                    type="button"
                    onClick={() => handleNavigate('add')}
                    className="text-[#1D6FE8] font-semibold hover:underline cursor-pointer"
                  >
                    Add your first activity
                  </button>
                </div>
              ) : (
                <div className="overflow-x-auto border border-slate-200 rounded-lg">
                  <table className="w-full text-left border-collapse text-xs">
                    <thead className="bg-slate-50 border-b border-slate-200 text-slate-600">
                      <tr>
                        <th className="py-2.5 px-3 font-semibold">ID</th>
                        <th className="py-2.5 px-3 font-semibold">Date</th>
                        <th className="py-2.5 px-3 font-semibold">Activity Type</th>
                        <th className="py-2.5 px-3 font-semibold text-right">Duration</th>
                        <th className="py-2.5 px-3 font-semibold text-right">Distance</th>
                        <th className="py-2.5 px-3 font-semibold text-right">Steps</th>
                        <th className="py-2.5 px-3 font-semibold text-right">Calories</th>
                        <th className="py-2.5 px-3 font-semibold">Notes</th>
                        <th className="py-2.5 px-3 font-semibold">Source</th>
                        <th className="py-2.5 px-3 font-semibold text-right">Action</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100">
                      {sortedAllActivities.map((act) => (
                        <tr key={act.activity_id} className="hover:bg-slate-50">
                          <td className="py-2.5 px-3 font-mono-num font-semibold text-slate-900">{act.activity_id}</td>
                          <td className="py-2.5 px-3 font-mono-num text-slate-600">{act.date}</td>
                          <td className="py-2.5 px-3 text-slate-800">{act.activity_type}</td>
                          <td className="py-2.5 px-3 font-mono-num text-right">{act.duration_minutes}m</td>
                          <td className="py-2.5 px-3 font-mono-num text-right">{act.distance_km.toFixed(2)} km</td>
                          <td className="py-2.5 px-3 font-mono-num text-right">{act.steps.toLocaleString()}</td>
                          <td className="py-2.5 px-3 font-mono-num text-right">{act.calories}</td>
                          <td className="py-2.5 px-3 text-slate-600 max-w-xs truncate">{act.notes || '—'}</td>
                          <td className="py-2.5 px-3 text-slate-500">{act.is_sample ? 'Sample' : 'User'}</td>
                          <td className="py-2.5 px-3 text-right">
                            <button
                              type="button"
                              aria-label={`Delete ${act.activity_id}`}
                              onClick={() => setDeleteTarget(act)}
                              className="inline-flex items-center gap-1 px-2.5 py-1 rounded text-red-700 hover:bg-red-50 font-medium cursor-pointer"
                            >
                              <Trash2 className="w-3.5 h-3.5" />
                              Delete
                            </button>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </div>
          )}

          {/* SCREEN 4: SEARCH & FILTER */}
          {screen === 'search' && (
            <div className="space-y-4">
              <div className="bg-white border border-slate-200 rounded-xl p-5 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3.5">
                <div>
                  <label className="block text-xs font-semibold text-slate-600 mb-1" htmlFor="s-id">Activity ID</label>
                  <input
                    id="s-id"
                    type="text"
                    value={searchId}
                    onChange={(e) => setSearchId(e.target.value)}
                    placeholder="e.g., ACT-001 or SMP"
                    className="w-full px-3 py-1.5 text-sm border border-slate-300 rounded-lg"
                  />
                </div>
                <div>
                  <label className="block text-xs font-semibold text-slate-600 mb-1" htmlFor="s-type">Activity Type</label>
                  <select
                    id="s-type"
                    value={searchType}
                    onChange={(e) => setSearchType(e.target.value)}
                    className="w-full px-3 py-1.5 text-sm border border-slate-300 rounded-lg bg-white"
                  >
                    <option value="All">All</option>
                    {VALID_ACTIVITY_TYPES.map((t) => (
                      <option key={t} value={t}>{t}</option>
                    ))}
                  </select>
                </div>
                <div>
                  <label className="block text-xs font-semibold text-slate-600 mb-1" htmlFor="s-exact">Exact Date</label>
                  <input
                    id="s-exact"
                    type="text"
                    value={searchExactDate}
                    onChange={(e) => setSearchExactDate(e.target.value)}
                    placeholder="YYYY-MM-DD"
                    className="w-full px-3 py-1.5 text-sm border border-slate-300 rounded-lg"
                  />
                </div>
                <div>
                  <label className="block text-xs font-semibold text-slate-600 mb-1" htmlFor="s-sort">Sort By</label>
                  <div className="flex gap-2">
                    <select
                      id="s-sort"
                      value={sortBy}
                      onChange={(e) => setSortBy(e.target.value as typeof sortBy)}
                      className="flex-1 px-2.5 py-1.5 text-sm border border-slate-300 rounded-lg bg-white"
                    >
                      <option value="date">Date</option>
                      <option value="duration">Duration</option>
                      <option value="distance">Distance</option>
                      <option value="calories">Calories</option>
                      <option value="steps">Steps</option>
                    </select>
                    <select
                      aria-label="Sort order"
                      value={sortOrder}
                      onChange={(e) => setSortOrder(e.target.value as 'desc' | 'asc')}
                      className="px-2.5 py-1.5 text-sm border border-slate-300 rounded-lg bg-white"
                    >
                      <option value="desc">Desc</option>
                      <option value="asc">Asc</option>
                    </select>
                  </div>
                </div>
                <div>
                  <label className="block text-xs font-semibold text-slate-600 mb-1" htmlFor="s-start">Start Date</label>
                  <input
                    id="s-start"
                    type="text"
                    value={searchStartDate}
                    onChange={(e) => setSearchStartDate(e.target.value)}
                    placeholder="YYYY-MM-DD"
                    className="w-full px-3 py-1.5 text-sm border border-slate-300 rounded-lg"
                  />
                </div>
                <div>
                  <label className="block text-xs font-semibold text-slate-600 mb-1" htmlFor="s-end">End Date</label>
                  <input
                    id="s-end"
                    type="text"
                    value={searchEndDate}
                    onChange={(e) => setSearchEndDate(e.target.value)}
                    placeholder="YYYY-MM-DD"
                    className="w-full px-3 py-1.5 text-sm border border-slate-300 rounded-lg"
                  />
                </div>
                <div className="sm:col-span-2 flex items-end">
                  <button
                    type="button"
                    onClick={() => {
                      setSearchId('');
                      setSearchType('All');
                      setSearchExactDate('');
                      setSearchStartDate('');
                      setSearchEndDate('');
                      setSortBy('date');
                      setSortOrder('desc');
                    }}
                    className="px-4 py-2 rounded-lg bg-slate-100 hover:bg-slate-200 text-slate-700 text-xs font-semibold cursor-pointer"
                  >
                    Reset Filters
                  </button>
                </div>
              </div>

              <div className="bg-white border border-slate-200 rounded-xl p-5 space-y-3">
                <div className="text-sm font-semibold text-slate-900">
                  Matching Records Found: {filteredSearchResults.length}
                </div>
                <div className="overflow-x-auto border border-slate-200 rounded-lg">
                  <table className="w-full text-left border-collapse text-xs">
                    <thead className="bg-slate-50 border-b border-slate-200 text-slate-600">
                      <tr>
                        <th className="py-2.5 px-3 font-semibold">ID</th>
                        <th className="py-2.5 px-3 font-semibold">Date</th>
                        <th className="py-2.5 px-3 font-semibold">Type</th>
                        <th className="py-2.5 px-3 font-semibold text-right">Duration</th>
                        <th className="py-2.5 px-3 font-semibold text-right">Distance</th>
                        <th className="py-2.5 px-3 font-semibold text-right">Steps</th>
                        <th className="py-2.5 px-3 font-semibold text-right">Calories</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100">
                      {filteredSearchResults.map((act) => (
                        <tr key={act.activity_id} className="hover:bg-slate-50">
                          <td className="py-2.5 px-3 font-mono-num font-semibold">{act.activity_id}</td>
                          <td className="py-2.5 px-3 font-mono-num">{act.date}</td>
                          <td className="py-2.5 px-3">{act.activity_type}</td>
                          <td className="py-2.5 px-3 font-mono-num text-right">{act.duration_minutes}m</td>
                          <td className="py-2.5 px-3 font-mono-num text-right">{act.distance_km.toFixed(2)} km</td>
                          <td className="py-2.5 px-3 font-mono-num text-right">{act.steps.toLocaleString()}</td>
                          <td className="py-2.5 px-3 font-mono-num text-right">{act.calories}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            </div>
          )}

          {/* SCREEN 5: FITNESS ANALYTICS */}
          {screen === 'analytics' && (
            <div className="space-y-5">
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
                <KpiCard label="Total Activities" value={String(summary.totalActivities)} sub={`${summary.activeDaysCount} active days`} />
                <KpiCard label="Total Walking Distance" value={`${summary.totalWalkingDistanceKm.toFixed(2)} km`} sub={`All activities: ${summary.totalDistanceKm.toFixed(2)} km`} />
                <KpiCard label="Avg Session Duration" value={`${summary.avgDurationMinutes.toFixed(1)} min`} sub={`Total: ${summary.totalDurationMinutes} min`} />
                <KpiCard label="Avg Daily Steps" value={Math.round(summary.avgDailySteps).toLocaleString()} sub={`Total: ${summary.totalSteps.toLocaleString()} steps`} />
                <KpiCard label="Calories Burned" value={`${Math.round(summary.totalCalories).toLocaleString()} kcal`} sub="Personal tracking estimate" />
                <KpiCard label="Most Frequent Activity" value={summary.mostFrequentActivity} sub={`${summary.mostFrequentCount} sessions`} />
                <KpiCard label="Most Active Day" value={summary.mostActiveDay} sub={`${summary.mostActiveDayDuration} min · ${summary.mostActiveDaySteps.toLocaleString()} steps`} />
                <KpiCard label="Activity Types Logged" value={String(Object.keys(summary.activityTypeCounts).length)} sub="Out of 6 categories" />
              </div>

              <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
                <div className="bg-white border border-slate-200 rounded-xl p-5">
                  <h3 className="text-sm font-bold text-slate-900 mb-3">Weekly Performance</h3>
                  <table className="w-full text-left text-xs border-collapse">
                    <thead>
                      <tr className="border-b border-slate-200 text-slate-500">
                        <th className="py-2">Week</th>
                        <th className="py-2 text-right">Acts</th>
                        <th className="py-2 text-right">Min</th>
                        <th className="py-2 text-right">Steps</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100">
                      {[...summary.weeklyPerformance].reverse().map((w) => (
                        <tr key={w.week}>
                          <td className="py-2 font-mono-num font-medium">{w.week}</td>
                          <td className="py-2 font-mono-num text-right">{w.activities}</td>
                          <td className="py-2 font-mono-num text-right">{Math.round(w.durationMinutes)}</td>
                          <td className="py-2 font-mono-num text-right">{w.steps.toLocaleString()}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>

                <div className="bg-white border border-slate-200 rounded-xl p-5">
                  <h3 className="text-sm font-bold text-slate-900 mb-3">Monthly Performance</h3>
                  <table className="w-full text-left text-xs border-collapse">
                    <thead>
                      <tr className="border-b border-slate-200 text-slate-500">
                        <th className="py-2">Month</th>
                        <th className="py-2 text-right">Acts</th>
                        <th className="py-2 text-right">Walk km</th>
                        <th className="py-2 text-right">Kcal</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100">
                      {[...summary.monthlyPerformance].reverse().map((m) => (
                        <tr key={m.month}>
                          <td className="py-2 font-mono-num font-medium">{m.month}</td>
                          <td className="py-2 font-mono-num text-right">{m.activities}</td>
                          <td className="py-2 font-mono-num text-right">{m.walkingDistanceKm.toFixed(1)}</td>
                          <td className="py-2 font-mono-num text-right">{Math.round(m.calories)}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>

                <div className="bg-white border border-slate-200 rounded-xl p-5 space-y-2.5">
                  <h3 className="text-sm font-bold text-slate-900">Simple Fitness Insights</h3>
                  <ul className="space-y-2 text-xs text-slate-700 leading-relaxed">
                    {insights.map((ins) => (
                      <li key={ins} className="p-2.5 rounded-lg bg-slate-50 border border-slate-200">
                        {ins}
                      </li>
                    ))}
                  </ul>
                  <p className="text-[11px] text-slate-500 pt-1">{DISCLAIMER_TEXT}</p>
                </div>
              </div>
            </div>
          )}

          {/* SCREEN 6: CHARTS & VISUALS */}
          {screen === 'charts' && (
            <ChartsView summary={summary} activeChart={activeChart} onSelectChart={setActiveChart} />
          )}

          {/* SCREEN 7: REPORTS & EXPORT */}
          {screen === 'reports' && (
            <div className="space-y-4">
              <div className="bg-white border border-slate-200 rounded-xl p-5 flex flex-wrap items-end gap-4">
                <div>
                  <label className="block text-xs font-semibold text-slate-600 mb-1" htmlFor="r-start">Start Date (YYYY-MM-DD)</label>
                  <input
                    id="r-start"
                    type="text"
                    value={reportStartDate}
                    onChange={(e) => setReportStartDate(e.target.value)}
                    placeholder="Optional"
                    className="px-3 py-2 text-sm border border-slate-300 rounded-lg w-40"
                  />
                </div>
                <div>
                  <label className="block text-xs font-semibold text-slate-600 mb-1" htmlFor="r-end">End Date (YYYY-MM-DD)</label>
                  <input
                    id="r-end"
                    type="text"
                    value={reportEndDate}
                    onChange={(e) => setReportEndDate(e.target.value)}
                    placeholder="Optional"
                    className="px-3 py-2 text-sm border border-slate-300 rounded-lg w-40"
                  />
                </div>
                <div>
                  <label className="block text-xs font-semibold text-slate-600 mb-1" htmlFor="r-fmt">Export Format</label>
                  <select
                    id="r-fmt"
                    value={reportFormat}
                    onChange={(e) => setReportFormat(e.target.value as typeof reportFormat)}
                    className="px-3 py-2 text-sm border border-slate-300 rounded-lg bg-white"
                  >
                    <option value="markdown">Markdown (.md)</option>
                    <option value="csv">CSV (.csv)</option>
                    <option value="json">JSON (.json)</option>
                    <option value="txt">Plain Text (.txt)</option>
                  </select>
                </div>
                <button
                  type="button"
                  onClick={handleDownloadReport}
                  disabled={!reportOutput.ok}
                  className="inline-flex items-center gap-2 px-4 py-2.5 rounded-lg bg-[#16A34A] hover:bg-[#15803D] disabled:opacity-50 text-white text-xs font-semibold cursor-pointer"
                >
                  <Download className="w-4 h-4" />
                  Export Report File
                </button>
              </div>

              <div className="bg-white border border-slate-200 rounded-xl p-5">
                <div className="text-sm font-bold text-slate-900 mb-3">Report Preview</div>
                {reportOutput.ok ? (
                  <pre className="p-4 rounded-lg bg-slate-50 border border-slate-200 text-xs font-mono-num overflow-x-auto max-h-[440px] text-slate-800 whitespace-pre-wrap">
                    {reportOutput.content}
                  </pre>
                ) : (
                  <div className="p-4 rounded-lg bg-red-50 border border-red-200 text-xs text-red-800">
                    {reportOutput.error}
                  </div>
                )}
              </div>
            </div>
          )}

          {/* SCREEN 8: IMPORT CSV */}
          {screen === 'import' && (
            <div className="space-y-4">
              <div className="bg-white border border-slate-200 rounded-xl p-5 space-y-3">
                <h2 className="text-base font-bold text-slate-900">Import Fitness Activities from CSV</h2>
                <p className="text-xs text-slate-600">
                  Required columns: <span className="font-mono-num">activity_id, date, activity_type, duration_minutes, distance_km, steps, calories</span>. Invalid rows and duplicate IDs are safely skipped with reasons listed below.
                </p>
                <div className="flex flex-wrap items-center gap-3 pt-1">
                  <label className="inline-flex items-center gap-2 px-4 py-2.5 rounded-lg bg-[#1D6FE8] hover:bg-[#1557B8] text-white text-xs font-semibold cursor-pointer">
                    <Upload className="w-4 h-4" />
                    Choose CSV File
                    <input type="file" accept=".csv" onChange={handleCsvFileUpload} className="sr-only" />
                  </label>
                  <button
                    type="button"
                    onClick={() => handleRunCsvImport('sample_data.csv', SAMPLE_IMPORT_CSV_TEXT)}
                    className="px-4 py-2.5 rounded-lg bg-[#16A34A] hover:bg-[#15803D] text-white text-xs font-semibold cursor-pointer"
                  >
                    Test Import with sample_data.csv
                  </button>
                </div>
              </div>

              {importResult && (
                <div className="bg-white border border-slate-200 rounded-xl p-5 space-y-3">
                  {importResult.error ? (
                    <div className="p-3 rounded-lg bg-red-50 border border-red-200 text-xs text-red-800">
                      {importResult.error}
                    </div>
                  ) : (
                    <>
                      <div className="text-sm font-bold text-slate-900">
                        Import Summary ({importResult.filename}): {importResult.importedCount} imported ·{' '}
                        {importResult.rejectedRows.length} rejected
                      </div>
                      {importResult.rejectedRows.length > 0 && (
                        <div className="overflow-x-auto border border-slate-200 rounded-lg">
                          <table className="w-full text-left text-xs border-collapse">
                            <thead className="bg-slate-50 border-b border-slate-200 text-slate-600">
                              <tr>
                                <th className="py-2 px-3">Row #</th>
                                <th className="py-2 px-3">Activity ID</th>
                                <th className="py-2 px-3">Rejection Reason</th>
                              </tr>
                            </thead>
                            <tbody className="divide-y divide-slate-100">
                              {importResult.rejectedRows.map((rej) => (
                                <tr key={`${rej.rowNumber}-${rej.activityId}`}>
                                  <td className="py-2 px-3 font-mono-num">{rej.rowNumber}</td>
                                  <td className="py-2 px-3 font-mono-num font-semibold">{rej.activityId}</td>
                                  <td className="py-2 px-3 text-red-700">{rej.reason}</td>
                                </tr>
                              ))}
                            </tbody>
                          </table>
                        </div>
                      )}
                    </>
                  )}
                </div>
              )}
            </div>
          )}

          {/* SCREEN 9: PYTHON PROJECT GUIDE */}
          {screen === 'python' && <PythonGuideView />}
        </main>
      </div>

      {/* Activity Details Modal */}
      {selectedDetails && (
        <div className="fixed inset-0 z-50 bg-slate-900/50 flex items-center justify-center p-4">
          <div className="bg-white border border-slate-200 rounded-xl max-w-md w-full p-5 space-y-3">
            <div className="flex items-center justify-between">
              <h3 className="text-sm font-bold text-slate-900">
                Activity Details — {selectedDetails.activity_id}
              </h3>
              <button
                type="button"
                aria-label="Close details"
                onClick={() => setSelectedDetails(null)}
                className="p-1 rounded hover:bg-slate-100 cursor-pointer"
              >
                <X className="w-4 h-4" />
              </button>
            </div>
            <dl className="grid grid-cols-2 gap-y-2 text-xs">
              <dt className="text-slate-500">Date</dt>
              <dd className="font-mono-num font-medium">{selectedDetails.date}</dd>
              <dt className="text-slate-500">Type</dt>
              <dd className="font-medium">{selectedDetails.activity_type}</dd>
              <dt className="text-slate-500">Duration</dt>
              <dd className="font-mono-num">{selectedDetails.duration_minutes} minutes</dd>
              <dt className="text-slate-500">Distance</dt>
              <dd className="font-mono-num">{selectedDetails.distance_km.toFixed(2)} km</dd>
              <dt className="text-slate-500">Steps</dt>
              <dd className="font-mono-num">{selectedDetails.steps.toLocaleString()}</dd>
              <dt className="text-slate-500">Calories</dt>
              <dd className="font-mono-num">{selectedDetails.calories} kcal</dd>
              <dt className="text-slate-500">Source</dt>
              <dd>{selectedDetails.is_sample ? 'Sample Dataset' : 'User Entry'}</dd>
            </dl>
            <div className="text-xs pt-1 border-t border-slate-100">
              <div className="text-slate-500 mb-1">Notes</div>
              <div className="text-slate-800">{selectedDetails.notes || '(none)'}</div>
            </div>
          </div>
        </div>
      )}

      {/* Delete Confirmation Modal */}
      {deleteTarget && (
        <div className="fixed inset-0 z-50 bg-slate-900/50 flex items-center justify-center p-4">
          <div className="bg-white border border-slate-200 rounded-xl max-w-sm w-full p-5 space-y-4">
            <h3 className="text-sm font-bold text-slate-900">Confirm Delete</h3>
            <p className="text-xs text-slate-600 leading-relaxed">
              Delete activity <span className="font-mono-num font-semibold text-slate-900">{deleteTarget.activity_id}</span>{' '}
              ({deleteTarget.activity_type} on {deleteTarget.date})?
            </p>
            <div className="flex items-center justify-end gap-2">
              <button
                type="button"
                onClick={() => setDeleteTarget(null)}
                className="px-3.5 py-2 rounded-lg bg-slate-100 text-slate-700 text-xs font-semibold cursor-pointer"
              >
                Cancel
              </button>
              <button
                type="button"
                onClick={handleConfirmDelete}
                className="px-3.5 py-2 rounded-lg bg-red-600 hover:bg-red-700 text-white text-xs font-semibold cursor-pointer"
              >
                Confirm Delete
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

function KpiCard({ label, value, sub }: { label: string; value: string; sub: string }) {
  return (
    <div className="bg-white border border-slate-200 rounded-xl p-4">
      <div className="text-xs font-medium text-slate-500">{label}</div>
      <div className="text-xl font-bold text-slate-900 font-mono-num mt-1">{value}</div>
      <div className="text-xs text-slate-500 mt-1">{sub}</div>
    </div>
  );
}
