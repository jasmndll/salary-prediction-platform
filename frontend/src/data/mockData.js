// Real aggregates exported from the IBM HR Analytics pipeline via ml/export_dashboard_data.py
import dashboardData from './dashboard.json';

export const DASHBOARD_DATA = dashboardData;
export const META = dashboardData.meta;
export const MODELS = dashboardData.models;
export const BY_DEPARTMENT = dashboardData.byDepartment;
export const BY_JOB_ROLE = dashboardData.byJobRole;
export const BY_JOB_LEVEL = dashboardData.byJobLevel;
export const BY_OVERTIME = dashboardData.byOverTime;
export const BY_BUSINESS_TRAVEL = dashboardData.byBusinessTravel;
export const EXPERIENCE_PROGRESSION = dashboardData.experienceProgression;
export const CAREER_PERSONAS = dashboardData.careerPersonas;
export const ASSOCIATION_RULES = dashboardData.associationRules;
export const PREDICTIONS = dashboardData.predictions;
export const SAMPLE_EMPLOYEES = dashboardData.sampleEmployees;
export const SCHEMA = dashboardData.schema;

/**
 * Call the future Spring Boot endpoint POST /api/predictions.
 * Falls back to a clearly marked client-side mock estimate until the backend is running.
 */
export async function requestSalaryPrediction(payload) {
  try {
    const response = await fetch('/api/predictions', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    if (!response.ok) {
      throw new Error(`HTTP ${response.status}`);
    }
    const data = await response.json();
    return { ...data, source: 'api' };
  } catch (_err) {
    // MOCK FALLBACK until Spring Boot backend (POST /api/predictions) exists
    const variant = payload.variant === 'benchmark' ? 'benchmark' : 'profile';
    const roleMatch = BY_JOB_ROLE.find((r) => r.JobRole === payload.JobRole);
    const levelMatch = BY_JOB_LEVEL.find((l) => l.JobLevel === Number(payload.JobLevel));
    const baseMedian =
      variant === 'benchmark' && levelMatch
        ? levelMatch.median
        : roleMatch
          ? roleMatch.median
          : META.medianIncome;
    const expAdj = 1 + (Number(payload.TotalWorkingYears || 0) - 10) * 0.015;
    const rawEst = Math.max(META.minIncome, Math.min(META.maxIncome, baseMedian * expAdj));
    const { q25, q75 } = MODELS[variant].residualRange;
    const round10 = (v) => Math.round(v / 10) * 10;
    const low = round10(rawEst * Math.exp(q25));
    const estimate = round10(rawEst);
    const high = round10(rawEst * Math.exp(q75));
    return {
      variant,
      estimate,
      low: Math.min(low, estimate),
      high: Math.max(high, estimate),
      period: 'month',
      source: 'mock-fallback',
    };
  }
}
