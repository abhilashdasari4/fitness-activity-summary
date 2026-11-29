import test from 'node:test';
import assert from 'node:assert/strict';
import {
  buildReportContent,
  calculateSummary,
  generateNextId,
  parseCsvImport,
  searchActivities,
  validateActivityInput,
} from './fitnessLogic';
import { INITIAL_SAMPLE_ACTIVITIES, SAMPLE_IMPORT_CSV_TEXT } from '../data/sampleActivities';

test('validation rejects zero duration, negative numbers, and letters', () => {
  const bad = validateActivityInput({
    activity_id: 'ACT-001',
    date: '2026-02-30',
    activity_type: 'Walking',
    duration_minutes: '0',
    distance_km: '-2',
    steps: 'abc',
    calories: '',
  });
  assert.equal(bad.isValid, false);
  assert.ok(bad.errors.length >= 4);
});

test('validation accepts optional empty distance and steps and flags unusual highs', () => {
  const res = validateActivityInput({
    activity_id: 'ACT-002',
    date: '2026-11-23',
    activity_type: 'Yoga',
    duration_minutes: '700',
    distance_km: '',
    steps: '',
    calories: '150',
  });
  assert.equal(res.isValid, true);
  assert.equal(res.cleanedData?.distance_km, 0);
  assert.equal(res.cleanedData?.steps, 0);
  assert.equal(res.warnings.length, 1);
});

test('summary calculations and search match 35 sample activities', () => {
  const summary = calculateSummary(INITIAL_SAMPLE_ACTIVITIES);
  assert.equal(summary.totalActivities, 35);
  assert.equal(summary.totalWalkingDistanceKm, 57.3);
  assert.equal(summary.mostFrequentActivity, 'Walking');
  assert.equal(summary.mostActiveDay, '2026-11-22');

  const cycling = searchActivities(INITIAL_SAMPLE_ACTIVITIES, { activityType: 'Cycling' });
  assert.equal(cycling.length, 5);
  assert.equal(generateNextId(INITIAL_SAMPLE_ACTIVITIES), 'ACT-001');
});

test('CSV import imports valid new rows and reports rejected rows', () => {
  const res = parseCsvImport(SAMPLE_IMPORT_CSV_TEXT, INITIAL_SAMPLE_ACTIVITIES);
  assert.equal(res.success, true);
  assert.equal(res.imported.length, 3);
  assert.equal(res.rejectedRows.length, 6);
});

test('report builder generates markdown, csv, json, and txt outputs', () => {
  for (const fmt of ['markdown', 'csv', 'json', 'txt'] as const) {
    const out = buildReportContent(INITIAL_SAMPLE_ACTIVITIES, fmt);
    assert.equal(out.ok, true);
    assert.ok(out.content.length > 50);
  }
});
