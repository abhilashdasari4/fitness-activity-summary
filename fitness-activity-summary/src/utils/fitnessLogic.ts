import { ActivityRecord, ActivityType, VALID_ACTIVITY_TYPES } from '../data/sampleActivities';

export const DISCLAIMER_TEXT =
  'Note: Calorie, step, and fitness summaries are personal tracking estimates, not medically accurate measurements.';

export const MAX_REASONABLE_DURATION_MINUTES = 600;
export const MAX_REASONABLE_DISTANCE_KM = 100;
export const MAX_REASONABLE_STEPS = 100000;
export const MAX_REASONABLE_CALORIES = 5000;

export interface RawActivityInput {
  activity_id: string;
  date: string;
  activity_type: string;
  duration_minutes: string | number;
  distance_km?: string | number;
  steps?: string | number;
  calories: string | number;
  notes?: string;
  is_sample?: boolean | string;
}

export interface ValidationResult {
  isValid: boolean;
  errors: string[];
  warnings: string[];
  cleanedData: ActivityRecord | null;
}

export interface FitnessSummary {
  totalActivities: number;
  totalDistanceKm: number;
  totalWalkingDistanceKm: number;
  totalDurationMinutes: number;
  totalCalories: number;
  totalSteps: number;
  avgDurationMinutes: number;
  avgDailySteps: number;
  activeDaysCount: number;
  mostFrequentActivity: string;
  mostFrequentCount: number;
  mostActiveDay: string;
  mostActiveDayDuration: number;
  mostActiveDaySteps: number;
  activityTypeCounts: Record<string, number>;
  dailyTotals: Array<{
    date: string;
    activities: number;
    durationMinutes: number;
    distanceKm: number;
    walkingDistanceKm: number;
    steps: number;
    calories: number;
  }>;
  weeklyPerformance: Array<{
    week: string;
    activities: number;
    durationMinutes: number;
    distanceKm: number;
    steps: number;
    calories: number;
  }>;
  monthlyPerformance: Array<{
    month: string;
    activities: number;
    durationMinutes: number;
    distanceKm: number;
    walkingDistanceKm: number;
    steps: number;
    calories: number;
  }>;
}

export function generateNextId(activities: ActivityRecord[], prefix = 'ACT'): string {
  let highest = 0;
  const existing = new Set<string>();
  for (const item of activities) {
    const id = item.activity_id.trim();
    existing.add(id.toUpperCase());
    if (id.toUpperCase().startsWith(prefix.toUpperCase() + '-')) {
      const part = id.split('-').pop() ?? '';
      if (/^\d+$/.test(part)) {
        const num = Number(part);
        if (num > highest) highest = num;
      }
    }
  }
  let nextNum = highest + 1;
  let candidate = `${prefix}-${String(nextNum).padStart(3, '0')}`;
  while (existing.has(candidate.toUpperCase())) {
    nextNum += 1;
    candidate = `${prefix}-${String(nextNum).padStart(3, '0')}`;
  }
  return candidate;
}

export function validateDateString(dateStr: string): {
  isValid: boolean;
  normalized: string;
  error: string;
  warning: string;
} {
  const text = (dateStr ?? '').trim();
  if (!text) {
    return {
      isValid: false,
      normalized: '',
      error: 'Activity date cannot be blank. Use YYYY-MM-DD format.',
      warning: '',
    };
  }
  const match = /^(\d{4})-(\d{2})-(\d{2})$/.exec(text);
  if (!match) {
    return {
      isValid: false,
      normalized: '',
      error: `Invalid date '${text}'. Please use YYYY-MM-DD format.`,
      warning: '',
    };
  }
  const year = Number(match[1]);
  const month = Number(match[2]);
  const day = Number(match[3]);
  const dt = new Date(Date.UTC(year, month - 1, day));
  if (
    dt.getUTCFullYear() !== year ||
    dt.getUTCMonth() + 1 !== month ||
    dt.getUTCDate() !== day
  ) {
    return {
      isValid: false,
      normalized: '',
      error: `Invalid calendar date '${text}'.`,
      warning: '',
    };
  }
  if (year < 2000) {
    return {
      isValid: false,
      normalized: '',
      error: 'Date year must be 2000 or later.',
      warning: '',
    };
  }
  const today = new Date().toISOString().slice(0, 10);
  const warning =
    text > today
      ? `The date '${text}' is in the future. Please verify if this was intentional.`
      : '';
  return { isValid: true, normalized: text, error: '', warning };
}

export function validateActivityInput(raw: RawActivityInput): ValidationResult {
  const errors: string[] = [];
  const warnings: string[] = [];

  const activityId = String(raw.activity_id ?? '').trim();
  if (!activityId) {
    errors.push('Activity ID cannot be blank.');
  }

  const dateRes = validateDateString(String(raw.date ?? ''));
  if (!dateRes.isValid) {
    errors.push(dateRes.error);
  } else if (dateRes.warning) {
    warnings.push(dateRes.warning);
  }

  const rawType = String(raw.activity_type ?? '').trim();
  const matchedType = VALID_ACTIVITY_TYPES.find(
    (t) => t.toLowerCase() === rawType.toLowerCase()
  );
  if (!rawType) {
    errors.push('Activity type cannot be blank.');
  } else if (!matchedType) {
    errors.push(
      `Invalid activity type '${rawType}'. Choose from: ${VALID_ACTIVITY_TYPES.join(', ')}.`
    );
  }

  const durText = String(raw.duration_minutes ?? '').trim();
  let duration = 0;
  if (!durText) {
    errors.push('Duration (minutes) cannot be blank.');
  } else if (Number.isNaN(Number(durText))) {
    errors.push('Duration (minutes) must be a valid number (do not enter letters).');
  } else {
    duration = Number(durText);
    if (duration < 0) errors.push('Duration (minutes) cannot be negative.');
    else if (duration === 0) errors.push('Duration (minutes) must be greater than zero.');
  }

  const distText = String(raw.distance_km ?? '').trim();
  let distance = 0;
  if (distText !== '') {
    if (Number.isNaN(Number(distText))) {
      errors.push('Distance (km) must be a valid number (do not enter letters).');
    } else {
      distance = Number(distText);
      if (distance < 0) errors.push('Distance (km) cannot be negative.');
    }
  }

  const stepsText = String(raw.steps ?? '').trim();
  let steps = 0;
  if (stepsText !== '') {
    if (Number.isNaN(Number(stepsText))) {
      errors.push('Steps must be a whole number (do not enter letters).');
    } else {
      const n = Number(stepsText);
      if (!Number.isInteger(n)) errors.push('Steps must be a whole number (no decimals).');
      else if (n < 0) errors.push('Steps cannot be negative.');
      else steps = n;
    }
  }

  const calText = String(raw.calories ?? '').trim();
  let calories = 0;
  if (calText === '') {
    errors.push('Calories burned cannot be blank.');
  } else if (Number.isNaN(Number(calText))) {
    errors.push('Calories burned must be a valid number (do not enter letters).');
  } else {
    calories = Number(calText);
    if (calories < 0) errors.push('Calories burned cannot be negative.');
  }

  if (errors.length > 0 || !matchedType) {
    return { isValid: false, errors, warnings, cleanedData: null };
  }

  if (duration > MAX_REASONABLE_DURATION_MINUTES) {
    warnings.push(
      `Unusually high duration (${duration} min > ${MAX_REASONABLE_DURATION_MINUTES} min).`
    );
  }
  if (distance > MAX_REASONABLE_DISTANCE_KM) {
    warnings.push(
      `Unusually high distance (${distance} km > ${MAX_REASONABLE_DISTANCE_KM} km).`
    );
  }
  if (steps > MAX_REASONABLE_STEPS) {
    warnings.push(
      `Unusually high step count (${steps.toLocaleString()} steps > ${MAX_REASONABLE_STEPS.toLocaleString()}).`
    );
  }
  if (calories > MAX_REASONABLE_CALORIES) {
    warnings.push(
      `Unusually high calories burned (${calories} kcal > ${MAX_REASONABLE_CALORIES} kcal).`
    );
  }

  const isSample =
    typeof raw.is_sample === 'string'
      ? ['true', '1', 'yes'].includes(raw.is_sample.trim().toLowerCase())
      : Boolean(raw.is_sample);

  return {
    isValid: true,
    errors: [],
    warnings,
    cleanedData: {
      activity_id: activityId,
      date: dateRes.normalized,
      activity_type: matchedType as ActivityType,
      duration_minutes: Math.round(duration * 100) / 100,
      distance_km: Math.round(distance * 100) / 100,
      steps,
      calories: Math.round(calories * 100) / 100,
      notes: String(raw.notes ?? '').trim(),
      is_sample: isSample,
    },
  };
}

function getIsoWeekKey(dateStr: string): string {
  const [y, m, d] = dateStr.split('-').map(Number);
  const dt = new Date(Date.UTC(y, m - 1, d));
  const dayNum = dt.getUTCDay() || 7;
  dt.setUTCDate(dt.getUTCDate() + 4 - dayNum);
  const yearStart = new Date(Date.UTC(dt.getUTCFullYear(), 0, 1));
  const weekNo = Math.ceil(((dt.getTime() - yearStart.getTime()) / 86400000 + 1) / 7);
  return `${dt.getUTCFullYear()}-W${String(weekNo).padStart(2, '0')}`;
}

export function calculateSummary(activities: ActivityRecord[]): FitnessSummary {
  if (activities.length === 0) {
    return {
      totalActivities: 0,
      totalDistanceKm: 0,
      totalWalkingDistanceKm: 0,
      totalDurationMinutes: 0,
      totalCalories: 0,
      totalSteps: 0,
      avgDurationMinutes: 0,
      avgDailySteps: 0,
      activeDaysCount: 0,
      mostFrequentActivity: 'N/A',
      mostFrequentCount: 0,
      mostActiveDay: 'N/A',
      mostActiveDayDuration: 0,
      mostActiveDaySteps: 0,
      activityTypeCounts: {},
      dailyTotals: [],
      weeklyPerformance: [],
      monthlyPerformance: [],
    };
  }

  let totalDistance = 0;
  let totalWalkingDistance = 0;
  let totalDuration = 0;
  let totalCalories = 0;
  let totalSteps = 0;

  const typeCounts: Record<string, number> = {};
  const dailyMap = new Map<
    string,
    {
      date: string;
      activities: number;
      durationMinutes: number;
      distanceKm: number;
      walkingDistanceKm: number;
      steps: number;
      calories: number;
    }
  >();
  const weeklyMap = new Map<
    string,
    {
      week: string;
      activities: number;
      durationMinutes: number;
      distanceKm: number;
      steps: number;
      calories: number;
    }
  >();
  const monthlyMap = new Map<
    string,
    {
      month: string;
      activities: number;
      durationMinutes: number;
      distanceKm: number;
      walkingDistanceKm: number;
      steps: number;
      calories: number;
    }
  >();

  for (const item of activities) {
    totalDistance += item.distance_km;
    if (item.activity_type === 'Walking') totalWalkingDistance += item.distance_km;
    totalDuration += item.duration_minutes;
    totalCalories += item.calories;
    totalSteps += item.steps;

    typeCounts[item.activity_type] = (typeCounts[item.activity_type] ?? 0) + 1;

    const dEntry = dailyMap.get(item.date) ?? {
      date: item.date,
      activities: 0,
      durationMinutes: 0,
      distanceKm: 0,
      walkingDistanceKm: 0,
      steps: 0,
      calories: 0,
    };
    dEntry.activities += 1;
    dEntry.durationMinutes += item.duration_minutes;
    dEntry.distanceKm += item.distance_km;
    if (item.activity_type === 'Walking') dEntry.walkingDistanceKm += item.distance_km;
    dEntry.steps += item.steps;
    dEntry.calories += item.calories;
    dailyMap.set(item.date, dEntry);

    const wKey = getIsoWeekKey(item.date);
    const wEntry = weeklyMap.get(wKey) ?? {
      week: wKey,
      activities: 0,
      durationMinutes: 0,
      distanceKm: 0,
      steps: 0,
      calories: 0,
    };
    wEntry.activities += 1;
    wEntry.durationMinutes += item.duration_minutes;
    wEntry.distanceKm += item.distance_km;
    wEntry.steps += item.steps;
    wEntry.calories += item.calories;
    weeklyMap.set(wKey, wEntry);

    const mKey = item.date.slice(0, 7);
    const mEntry = monthlyMap.get(mKey) ?? {
      month: mKey,
      activities: 0,
      durationMinutes: 0,
      distanceKm: 0,
      walkingDistanceKm: 0,
      steps: 0,
      calories: 0,
    };
    mEntry.activities += 1;
    mEntry.durationMinutes += item.duration_minutes;
    mEntry.distanceKm += item.distance_km;
    if (item.activity_type === 'Walking') mEntry.walkingDistanceKm += item.distance_km;
    mEntry.steps += item.steps;
    mEntry.calories += item.calories;
    monthlyMap.set(mKey, mEntry);
  }

  const dailyTotals = Array.from(dailyMap.values()).sort((a, b) =>
    a.date.localeCompare(b.date)
  );
  const weeklyPerformance = Array.from(weeklyMap.values()).sort((a, b) =>
    a.week.localeCompare(b.week)
  );
  const monthlyPerformance = Array.from(monthlyMap.values()).sort((a, b) =>
    a.month.localeCompare(b.month)
  );

  let mostFrequentActivity = 'N/A';
  let mostFrequentCount = 0;
  for (const [k, count] of Object.entries(typeCounts)) {
    if (count > mostFrequentCount) {
      mostFrequentActivity = k;
      mostFrequentCount = count;
    }
  }

  let peakDay = dailyTotals[0];
  for (const d of dailyTotals) {
    if (
      d.durationMinutes > peakDay.durationMinutes ||
      (d.durationMinutes === peakDay.durationMinutes && d.steps > peakDay.steps)
    ) {
      peakDay = d;
    }
  }

  return {
    totalActivities: activities.length,
    totalDistanceKm: Math.round(totalDistance * 100) / 100,
    totalWalkingDistanceKm: Math.round(totalWalkingDistance * 100) / 100,
    totalDurationMinutes: Math.round(totalDuration * 100) / 100,
    totalCalories: Math.round(totalCalories * 100) / 100,
    totalSteps,
    avgDurationMinutes: Math.round((totalDuration / activities.length) * 10) / 10,
    avgDailySteps: Math.round((totalSteps / dailyTotals.length) * 10) / 10,
    activeDaysCount: dailyTotals.length,
    mostFrequentActivity,
    mostFrequentCount,
    mostActiveDay: peakDay.date,
    mostActiveDayDuration: Math.round(peakDay.durationMinutes * 10) / 10,
    mostActiveDaySteps: peakDay.steps,
    activityTypeCounts: typeCounts,
    dailyTotals,
    weeklyPerformance,
    monthlyPerformance,
  };
}

export function generateInsights(summary: FitnessSummary): string[] {
  if (summary.totalActivities === 0) {
    return ['No activities recorded yet. Add your first walk or workout to unlock insights.'];
  }
  const insights: string[] = [];
  insights.push(
    `Top Activity: ${summary.mostFrequentActivity} is your most frequent activity (${summary.mostFrequentCount} of ${summary.totalActivities} sessions).`
  );
  if (summary.avgDailySteps >= 10000) {
    insights.push(
      `Strong Daily Movement: You average ${Math.round(summary.avgDailySteps).toLocaleString()} steps per active day, above a 10,000-step daily benchmark.`
    );
  } else if (summary.avgDailySteps >= 7000) {
    insights.push(
      `Steady Daily Movement: You average ${Math.round(summary.avgDailySteps).toLocaleString()} steps per active day, close to a 10,000-step goal.`
    );
  } else {
    insights.push(
      `Room to Grow Steps: Your active-day average is ${Math.round(summary.avgDailySteps).toLocaleString()} steps. Adding a 15-minute walk can steadily raise your average.`
    );
  }
  insights.push(
    `Session Consistency: Your average workout lasts ${summary.avgDurationMinutes.toFixed(1)} minutes across ${summary.activeDaysCount} active days.`
  );
  const variety = Object.keys(summary.activityTypeCounts).length;
  insights.push(
    `Activity Variety: You have logged ${variety} distinct activity type${variety === 1 ? '' : 's'}.`
  );
  insights.push(
    `Peak Day: ${summary.mostActiveDay} was your most active day with ${summary.mostActiveDayDuration} minutes and ${summary.mostActiveDaySteps.toLocaleString()} steps.`
  );
  if (summary.weeklyPerformance.length >= 2) {
    const prev = summary.weeklyPerformance[summary.weeklyPerformance.length - 2];
    const curr = summary.weeklyPerformance[summary.weeklyPerformance.length - 1];
    const diff = curr.durationMinutes - prev.durationMinutes;
    if (diff > 0) {
      insights.push(
        `Weekly Trend: ${curr.week} had ${diff.toFixed(0)} more exercise minutes than ${prev.week}.`
      );
    } else if (diff < 0) {
      insights.push(
        `Weekly Trend: ${curr.week} had ${Math.abs(diff).toFixed(0)} fewer exercise minutes than ${prev.week}.`
      );
    }
  }
  return insights;
}

export function searchActivities(
  activities: ActivityRecord[],
  filters: {
    activityId?: string;
    activityType?: string;
    exactDate?: string;
    startDate?: string;
    endDate?: string;
    sortBy?: 'date' | 'duration' | 'distance' | 'calories' | 'steps';
    descending?: boolean;
  }
): ActivityRecord[] {
  const idQuery = (filters.activityId ?? '').trim().toLowerCase();
  const typeQuery = (filters.activityType ?? 'All').trim().toLowerCase();
  const exactDate = (filters.exactDate ?? '').trim();
  const startDate = (filters.startDate ?? '').trim();
  const endDate = (filters.endDate ?? '').trim();
  const descending = filters.descending ?? true;

  const matched = activities.filter((item) => {
    if (idQuery && !item.activity_id.toLowerCase().includes(idQuery)) return false;
    if (typeQuery && typeQuery !== 'all' && item.activity_type.toLowerCase() !== typeQuery)
      return false;
    if (exactDate && item.date !== exactDate) return false;
    if (startDate && item.date < startDate) return false;
    if (endDate && item.date > endDate) return false;
    return true;
  });

  const sortBy = filters.sortBy ?? 'date';
  matched.sort((a, b) => {
    let cmp = 0;
    if (sortBy === 'duration') cmp = a.duration_minutes - b.duration_minutes;
    else if (sortBy === 'distance') cmp = a.distance_km - b.distance_km;
    else if (sortBy === 'calories') cmp = a.calories - b.calories;
    else if (sortBy === 'steps') cmp = a.steps - b.steps;
    else cmp = a.date.localeCompare(b.date) || a.activity_id.localeCompare(b.activity_id);
    return descending ? -cmp : cmp;
  });

  return matched;
}

export function parseCsvImport(
  csvText: string,
  existingActivities: ActivityRecord[]
): {
  success: boolean;
  error: string;
  imported: ActivityRecord[];
  rejectedRows: Array<{ rowNumber: number; activityId: string; reason: string }>;
  warnings: string[];
} {
  const lines = csvText
    .split(/\r?\n/)
    .map((l) => l.trim())
    .filter((l) => l.length > 0);
  if (lines.length === 0) {
    return {
      success: false,
      error: 'CSV file is empty or missing a header row.',
      imported: [],
      rejectedRows: [],
      warnings: [],
    };
  }

  const headers = lines[0].split(',').map((h) => h.trim());
  const required = [
    'activity_id',
    'date',
    'activity_type',
    'duration_minutes',
    'distance_km',
    'steps',
    'calories',
  ];
  const missing = required.filter((col) => !headers.includes(col));
  if (missing.length > 0) {
    return {
      success: false,
      error: `Missing required CSV columns: ${missing.join(', ')}`,
      imported: [],
      rejectedRows: [],
      warnings: [],
    };
  }

  const seenIds = new Set(existingActivities.map((a) => a.activity_id.toLowerCase()));
  const imported: ActivityRecord[] = [];
  const rejectedRows: Array<{ rowNumber: number; activityId: string; reason: string }> = [];
  const warnings: string[] = [];

  for (let i = 1; i < lines.length; i++) {
    const rowNumber = i + 1;
    const cells = lines[i].split(',').map((c) => c.trim());
    const rowObj: Record<string, string> = {};
    headers.forEach((h, idx) => {
      rowObj[h] = cells[idx] ?? '';
    });

    const validation = validateActivityInput({
      activity_id: rowObj.activity_id ?? '',
      date: rowObj.date ?? '',
      activity_type: rowObj.activity_type ?? '',
      duration_minutes: rowObj.duration_minutes ?? '',
      distance_km: rowObj.distance_km ?? '',
      steps: rowObj.steps ?? '',
      calories: rowObj.calories ?? '',
      notes: rowObj.notes ?? '',
      is_sample: rowObj.is_sample ?? 'false',
    });

    if (!validation.isValid || !validation.cleanedData) {
      rejectedRows.push({
        rowNumber,
        activityId: rowObj.activity_id || '(blank)',
        reason: validation.errors.join('; '),
      });
      continue;
    }

    const idKey = validation.cleanedData.activity_id.toLowerCase();
    if (seenIds.has(idKey)) {
      rejectedRows.push({
        rowNumber,
        activityId: validation.cleanedData.activity_id,
        reason: `Duplicate Activity ID '${validation.cleanedData.activity_id}' already exists.`,
      });
      continue;
    }

    seenIds.add(idKey);
    imported.push(validation.cleanedData);
    for (const w of validation.warnings) {
      warnings.push(`Row ${rowNumber} (${validation.cleanedData.activity_id}): ${w}`);
    }
  }

  return { success: true, error: '', imported, rejectedRows, warnings };
}

export function buildReportContent(
  activities: ActivityRecord[],
  format: 'csv' | 'json' | 'markdown' | 'txt',
  startDate = '',
  endDate = ''
): { ok: boolean; error: string; content: string; filename: string } {
  if (startDate) {
    const res = validateDateString(startDate);
    if (!res.isValid) return { ok: false, error: `Start Date: ${res.error}`, content: '', filename: '' };
  }
  if (endDate) {
    const res = validateDateString(endDate);
    if (!res.isValid) return { ok: false, error: `End Date: ${res.error}`, content: '', filename: '' };
  }
  if (startDate && endDate && startDate > endDate) {
    return { ok: false, error: 'Start date cannot be after end date.', content: '', filename: '' };
  }

  const filtered = searchActivities(activities, { startDate, endDate, sortBy: 'date', descending: true });
  const summary = calculateSummary(filtered);
  const insights = generateInsights(summary);
  const generatedAt = new Date().toISOString().replace('T', ' ').slice(0, 19);
  const rangeLabel =
    startDate && endDate
      ? `${startDate} to ${endDate}`
      : startDate
        ? `From ${startDate} onwards`
        : endDate
          ? `Up to ${endDate}`
          : 'All Recorded Dates';

  const stamp = new Date().toISOString().replace(/[-:T]/g, '').slice(0, 14);

  if (format === 'json') {
    return {
      ok: true,
      error: '',
      filename: `fitness_report_${stamp}.json`,
      content: JSON.stringify(
        {
          report_title: 'Fitness Activity Summary Report',
          generated_at: generatedAt,
          date_range: rangeLabel,
          summary,
          insights,
          disclaimer: DISCLAIMER_TEXT,
          activities: filtered,
        },
        null,
        2
      ),
    };
  }

  if (format === 'csv') {
    const rows = [
      'activity_id,date,activity_type,duration_minutes,distance_km,steps,calories,notes,is_sample',
      ...filtered.map(
        (a) =>
          `${a.activity_id},${a.date},${a.activity_type},${a.duration_minutes},${a.distance_km},${a.steps},${a.calories},"${a.notes.replace(/"/g, '""')}",${a.is_sample}`
      ),
    ];
    return {
      ok: true,
      error: '',
      filename: `fitness_report_${stamp}.csv`,
      content: rows.join('\n'),
    };
  }

  if (format === 'markdown') {
    const lines = [
      '# Fitness Activity Summary Report',
      '',
      `- **Generated On:** ${generatedAt}`,
      `- **Selected Date Range:** ${rangeLabel}`,
      '',
      '## Summary Statistics',
      '',
      '| Metric | Value |',
      '|---|---|',
      `| Total Activities | ${summary.totalActivities} |`,
      `| Total Distance | ${summary.totalDistanceKm.toFixed(2)} km |`,
      `| Total Walking Distance | ${summary.totalWalkingDistanceKm.toFixed(2)} km |`,
      `| Total Duration | ${summary.totalDurationMinutes.toFixed(1)} min |`,
      `| Total Calories Burned | ${summary.totalCalories.toFixed(1)} kcal |`,
      `| Total Steps | ${summary.totalSteps.toLocaleString()} |`,
      `| Average Duration | ${summary.avgDurationMinutes.toFixed(1)} min/session |`,
      `| Average Daily Steps | ${summary.avgDailySteps.toLocaleString()} steps/day |`,
      `| Most Frequent Activity | ${summary.mostFrequentActivity} (${summary.mostFrequentCount} sessions) |`,
      `| Most Active Day | ${summary.mostActiveDay} (${summary.mostActiveDayDuration} min) |`,
      '',
      '## Fitness Insights',
      '',
      ...insights.map((line) => `- ${line}`),
      '',
      `> ${DISCLAIMER_TEXT}`,
    ];
    return { ok: true, error: '', filename: `fitness_report_${stamp}.md`, content: lines.join('\n') };
  }

  const txtLines = [
    '============================================================',
    '               FITNESS ACTIVITY SUMMARY REPORT              ',
    '============================================================',
    `Generated On : ${generatedAt}`,
    `Date Range   : ${rangeLabel}`,
    '------------------------------------------------------------',
    `Total Activities       : ${summary.totalActivities}`,
    `Total Distance         : ${summary.totalDistanceKm.toFixed(2)} km`,
    `Total Walking Distance : ${summary.totalWalkingDistanceKm.toFixed(2)} km`,
    `Total Duration         : ${summary.totalDurationMinutes.toFixed(1)} min`,
    `Total Calories Burned  : ${summary.totalCalories.toFixed(1)} kcal`,
    `Total Steps            : ${summary.totalSteps.toLocaleString()}`,
    `Avg Exercise Duration  : ${summary.avgDurationMinutes.toFixed(1)} min`,
    `Avg Daily Steps        : ${summary.avgDailySteps.toLocaleString()}`,
    `Most Frequent Activity : ${summary.mostFrequentActivity}`,
    `Most Active Day        : ${summary.mostActiveDay}`,
    '------------------------------------------------------------',
    'FITNESS INSIGHTS:',
    ...insights.map((ins, i) => `  ${i + 1}. ${ins}`),
    '------------------------------------------------------------',
    DISCLAIMER_TEXT,
    '============================================================',
  ];
  return { ok: true, error: '', filename: `fitness_report_${stamp}.txt`, content: txtLines.join('\n') };
}
