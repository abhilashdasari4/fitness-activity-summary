export type ActivityType =
  | 'Walking'
  | 'Running'
  | 'Cycling'
  | 'Gym'
  | 'Yoga'
  | 'Other';

export interface ActivityRecord {
  activity_id: string;
  date: string;
  activity_type: ActivityType;
  duration_minutes: number;
  distance_km: number;
  steps: number;
  calories: number;
  notes: string;
  is_sample: boolean;
}

export const VALID_ACTIVITY_TYPES: ActivityType[] = [
  'Walking',
  'Running',
  'Cycling',
  'Gym',
  'Yoga',
  'Other',
];

export const INITIAL_SAMPLE_ACTIVITIES: ActivityRecord[] = [
  { activity_id: 'SMP-001', date: '2026-10-20', activity_type: 'Walking', duration_minutes: 40, distance_km: 3.2, steps: 4500, calories: 175, notes: 'Sample: Morning campus walk', is_sample: true },
  { activity_id: 'SMP-002', date: '2026-10-21', activity_type: 'Running', duration_minutes: 30, distance_km: 4.8, steps: 5600, calories: 320, notes: 'Sample: Evening track run', is_sample: true },
  { activity_id: 'SMP-003', date: '2026-10-22', activity_type: 'Yoga', duration_minutes: 45, distance_km: 0, steps: 0, calories: 140, notes: 'Sample: Morning flexibility session', is_sample: true },
  { activity_id: 'SMP-004', date: '2026-10-23', activity_type: 'Walking', duration_minutes: 55, distance_km: 4.5, steps: 6300, calories: 240, notes: 'Sample: Park loop walk', is_sample: true },
  { activity_id: 'SMP-005', date: '2026-10-24', activity_type: 'Cycling', duration_minutes: 50, distance_km: 14.2, steps: 0, calories: 410, notes: 'Sample: Lake road cycling', is_sample: true },
  { activity_id: 'SMP-006', date: '2026-10-25', activity_type: 'Gym', duration_minutes: 60, distance_km: 0, steps: 1200, calories: 360, notes: 'Sample: Upper body strength training', is_sample: true },
  { activity_id: 'SMP-007', date: '2026-10-26', activity_type: 'Walking', duration_minutes: 35, distance_km: 2.8, steps: 3900, calories: 150, notes: 'Sample: Evening brisk walk', is_sample: true },
  { activity_id: 'SMP-008', date: '2026-10-27', activity_type: 'Running', duration_minutes: 25, distance_km: 3.9, steps: 4700, calories: 275, notes: 'Sample: Interval jog', is_sample: true },
  { activity_id: 'SMP-009', date: '2026-10-28', activity_type: 'Other', duration_minutes: 30, distance_km: 0, steps: 2100, calories: 180, notes: 'Sample: Badminton practice', is_sample: true },
  { activity_id: 'SMP-010', date: '2026-10-29', activity_type: 'Walking', duration_minutes: 65, distance_km: 5.4, steps: 7800, calories: 295, notes: 'Sample: Long riverside walk', is_sample: true },
  { activity_id: 'SMP-011', date: '2026-10-30', activity_type: 'Cycling', duration_minutes: 40, distance_km: 11.5, steps: 0, calories: 330, notes: 'Sample: Stationary bike workout', is_sample: true },
  { activity_id: 'SMP-012', date: '2026-10-31', activity_type: 'Yoga', duration_minutes: 30, distance_km: 0, steps: 0, calories: 95, notes: 'Sample: Evening relaxation yoga', is_sample: true },
  { activity_id: 'SMP-013', date: '2026-11-01', activity_type: 'Walking', duration_minutes: 50, distance_km: 4.1, steps: 5900, calories: 220, notes: 'Sample: Sunday morning walk', is_sample: true },
  { activity_id: 'SMP-014', date: '2026-11-02', activity_type: 'Gym', duration_minutes: 55, distance_km: 0, steps: 1400, calories: 340, notes: 'Sample: Core and cardio session', is_sample: true },
  { activity_id: 'SMP-015', date: '2026-11-03', activity_type: 'Walking', duration_minutes: 45, distance_km: 3.7, steps: 5200, calories: 195, notes: 'Sample: Post-dinner stroll', is_sample: true },
  { activity_id: 'SMP-016', date: '2026-11-04', activity_type: 'Running', duration_minutes: 35, distance_km: 5.5, steps: 6500, calories: 380, notes: 'Sample: 5K tempo run', is_sample: true },
  { activity_id: 'SMP-017', date: '2026-11-05', activity_type: 'Other', duration_minutes: 45, distance_km: 0, steps: 3400, calories: 260, notes: 'Sample: Basketball drills', is_sample: true },
  { activity_id: 'SMP-018', date: '2026-11-06', activity_type: 'Walking', duration_minutes: 70, distance_km: 5.8, steps: 8400, calories: 315, notes: 'Sample: Weekend trail walk', is_sample: true },
  { activity_id: 'SMP-019', date: '2026-11-07', activity_type: 'Cycling', duration_minutes: 60, distance_km: 18.0, steps: 0, calories: 490, notes: 'Sample: Highway endurance ride', is_sample: true },
  { activity_id: 'SMP-020', date: '2026-11-08', activity_type: 'Yoga', duration_minutes: 40, distance_km: 0, steps: 0, calories: 125, notes: 'Sample: Guided breathing and poses', is_sample: true },
  { activity_id: 'SMP-021', date: '2026-11-09', activity_type: 'Walking', duration_minutes: 30, distance_km: 2.4, steps: 3400, calories: 130, notes: 'Sample: Short afternoon walk', is_sample: true },
  { activity_id: 'SMP-022', date: '2026-11-10', activity_type: 'Gym', duration_minutes: 50, distance_km: 0, steps: 1100, calories: 310, notes: 'Sample: Leg day workout', is_sample: true },
  { activity_id: 'SMP-023', date: '2026-11-11', activity_type: 'Running', duration_minutes: 40, distance_km: 6.2, steps: 7400, calories: 430, notes: 'Sample: Steady pace run', is_sample: true },
  { activity_id: 'SMP-024', date: '2026-11-12', activity_type: 'Walking', duration_minutes: 60, distance_km: 4.9, steps: 7100, calories: 265, notes: 'Sample: Botanical garden walk', is_sample: true },
  { activity_id: 'SMP-025', date: '2026-11-13', activity_type: 'Other', duration_minutes: 20, distance_km: 0, steps: 1500, calories: 110, notes: 'Sample: Skipping rope warm-up', is_sample: true },
  { activity_id: 'SMP-026', date: '2026-11-14', activity_type: 'Cycling', duration_minutes: 45, distance_km: 12.8, steps: 0, calories: 365, notes: 'Sample: Park cycling loop', is_sample: true },
  { activity_id: 'SMP-027', date: '2026-11-15', activity_type: 'Walking', duration_minutes: 75, distance_km: 6.3, steps: 9200, calories: 340, notes: 'Sample: Sunday long walk', is_sample: true },
  { activity_id: 'SMP-028', date: '2026-11-16', activity_type: 'Yoga', duration_minutes: 1, distance_km: 0, steps: 0, calories: 5, notes: 'Sample: Boundary test minimum 1-min stretch', is_sample: true },
  { activity_id: 'SMP-029', date: '2026-11-17', activity_type: 'Running', duration_minutes: 32, distance_km: 5.0, steps: 6100, calories: 350, notes: 'Sample: Morning 5K run', is_sample: true },
  { activity_id: 'SMP-030', date: '2026-11-18', activity_type: 'Walking', duration_minutes: 50, distance_km: 4.0, steps: 5800, calories: 215, notes: 'Sample: Campus round walk', is_sample: true },
  { activity_id: 'SMP-031', date: '2026-11-19', activity_type: 'Gym', duration_minutes: 65, distance_km: 0, steps: 1600, calories: 395, notes: 'Sample: Full body circuit', is_sample: true },
  { activity_id: 'SMP-032', date: '2026-11-20', activity_type: 'Walking', duration_minutes: 42, distance_km: 3.4, steps: 4900, calories: 185, notes: 'Sample: Midday brisk walk', is_sample: true },
  { activity_id: 'SMP-033', date: '2026-11-21', activity_type: 'Cycling', duration_minutes: 55, distance_km: 16.4, steps: 0, calories: 450, notes: 'Sample: Morning hill ride', is_sample: true },
  { activity_id: 'SMP-034', date: '2026-11-22', activity_type: 'Walking', duration_minutes: 80, distance_km: 6.8, steps: 9800, calories: 370, notes: 'Sample: Weekend sunrise walk', is_sample: true },
  { activity_id: 'SMP-035', date: '2026-11-22', activity_type: 'Yoga', duration_minutes: 35, distance_km: 0, steps: 0, calories: 110, notes: 'Sample: Evening recovery stretch', is_sample: true },
];

export const SAMPLE_IMPORT_CSV_TEXT = `activity_id,date,activity_type,duration_minutes,distance_km,steps,calories,notes,is_sample
SMP-035,2026-11-22,Yoga,35,0,0,110,Sample: Duplicate ID test row,True
SMP-036,2026-11-23,Walking,48,3.9,5500,210,Sample: Morning brisk walk,True
SMP-037,2026-11-23,Gym,45,0,900,285,Sample: Strength and mobility,True
SMP-038,2026-11-23,Other,15,0,800,0,Sample: Boundary test zero calories stretch,True
SMP-BAD1,2026-11-23,Walking,-20,2.0,2500,100,Invalid test: negative duration,True
SMP-BAD2,2026-11-23,Running,30,4.0,4500,abc,Invalid test: letters in calories,True
SMP-BAD3,2026-02-30,Cycling,40,10.0,0,250,Invalid test: nonexistent calendar date,True
SMP-BAD4,2026-11-23,,25,1.5,2000,120,Invalid test: blank activity type,True
SMP-BAD5,2026-11-23,Walking,0,1.0,1200,80,Invalid test: zero duration,True`;
