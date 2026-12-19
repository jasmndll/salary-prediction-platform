import React, { useState, useEffect } from 'react';
import { X, Sparkles, CheckCircle2, SlidersHorizontal } from 'lucide-react';
import { SCHEMA, META, requestSalaryPrediction } from '../data/mockData';

function buildInitialValues(variant) {
  const vSchema = SCHEMA.variants[variant];
  const values = {};
  Object.entries(vSchema.categorical).forEach(([col, opts]) => {
    values[col] = opts[0];
  });
  Object.entries(vSchema.numeric).forEach(([col, bounds]) => {
    const mid = Math.round((bounds.min + bounds.max) / 3);
    values[col] = Math.min(Math.max(bounds.min, mid), bounds.max);
  });
  // Sensible defaults for common fields
  if (vSchema.categorical.Department?.includes('Research & Development')) {
    values.Department = 'Research & Development';
  }
  if (vSchema.categorical.JobRole?.includes('Research Scientist')) {
    values.JobRole = 'Research Scientist';
  }
  if (vSchema.categorical.BusinessTravel?.includes('Travel_Rarely')) {
    values.BusinessTravel = 'Travel_Rarely';
  }
  if (vSchema.categorical.OverTime?.includes('No')) {
    values.OverTime = 'No';
  }
  if ('Age' in values) values.Age = 35;
  if ('TotalWorkingYears' in values) values.TotalWorkingYears = 10;
  if ('YearsAtCompany' in values) values.YearsAtCompany = 5;
  if ('YearsInCurrentRole' in values) values.YearsInCurrentRole = 3;
  if ('YearsSinceLastPromotion' in values) values.YearsSinceLastPromotion = 1;
  if ('YearsWithCurrManager' in values) values.YearsWithCurrManager = 3;
  if ('NumCompaniesWorked' in values) values.NumCompaniesWorked = 2;
  if ('JobLevel' in values) values.JobLevel = 2;
  if ('Education' in values) values.Education = 3;
  if ('PerformanceRating' in values) values.PerformanceRating = 3;
  return values;
}

export default function PredictorModal({ isOpen, onClose }) {
  const [variant, setVariant] = useState(SCHEMA.default_variant || 'profile');
  const [formValues, setFormValues] = useState(() =>
    buildInitialValues(SCHEMA.default_variant || 'profile')
  );
  const [prediction, setPrediction] = useState(null);
  const [isCalculating, setIsCalculating] = useState(false);

  useEffect(() => {
    setFormValues((prev) => {
      const next = buildInitialValues(variant);
      Object.keys(next).forEach((k) => {
        if (k in prev) next[k] = prev[k];
      });
      return next;
    });
    setPrediction(null);
  }, [variant]);

  if (!isOpen) return null;

  const vSchema = SCHEMA.variants[variant];

  const handleFieldChange = (col, value, isNumeric) => {
    setFormValues((prev) => ({
      ...prev,
      [col]: isNumeric ? Number(value) : value,
    }));
  };

  const handlePredict = async (e) => {
    e.preventDefault();
    setIsCalculating(true);
    const payload = { variant, ...formValues };
    const result = await requestSalaryPrediction(payload);
    setPrediction(result);
    setIsCalculating(false);
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 sm:p-6 overflow-y-auto">
      <div
        onClick={onClose}
        className="fixed inset-0 bg-black/70 backdrop-blur-sm transition-opacity"
      />

      <div className="relative w-full max-w-3xl rounded-2xl bg-white border border-slate-200 text-slate-900 dark:bg-[#16171b] dark:border-dark-border dark:text-gray-200 shadow-2xl p-6 sm:p-8 z-10 max-h-[90vh] overflow-y-auto">
        <div className="flex items-center justify-between pb-4 border-b border-slate-200 dark:border-dark-border">
          <div className="flex items-center gap-3">
            <div className="h-10 w-10 rounded-xl bg-gradient-to-tr from-emerald-600 to-teal-400 flex items-center justify-center text-white shadow-lg shadow-emerald-500/20">
              <Sparkles className="h-5 w-5" />
            </div>
            <div>
              <h2 className="text-lg font-bold text-slate-900 dark:text-white">
                MonthlyIncome Estimator
              </h2>
              <p className="text-xs text-slate-500 dark:text-gray-400">
                IBM HR Analytics ({META.totalEmployees.toLocaleString()} employees) · Targets POST /api/predictions
              </p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="h-8 w-8 rounded-lg flex items-center justify-center text-slate-400 hover:bg-slate-100 hover:text-slate-800 dark:text-gray-400 dark:hover:bg-dark-card dark:hover:text-white transition-colors"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        {/* Variant Toggle */}
        <div className="mt-5 flex flex-wrap items-center gap-2">
          <span className="text-xs font-semibold text-slate-500 dark:text-gray-400 flex items-center gap-1.5 mr-2">
            <SlidersHorizontal className="h-3.5 w-3.5" /> Model Variant:
          </span>
          {SCHEMA.allowed_variants.map((v) => (
            <button
              key={v}
              type="button"
              onClick={() => setVariant(v)}
              className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition-all border ${
                variant === v
                  ? 'bg-emerald-500 text-white border-emerald-500 shadow-sm'
                  : 'bg-slate-50 dark:bg-dark-surface text-slate-600 dark:text-gray-300 border-slate-200 dark:border-dark-border hover:border-emerald-400'
              }`}
            >
              {v === 'profile'
                ? 'Profile (Candidate Offer — no JobLevel)'
                : 'Benchmark (Internal Equity — includes JobLevel)'}
            </button>
          ))}
        </div>

        <form onSubmit={handlePredict} className="mt-5 space-y-5">
          {/* Categorical Inputs */}
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
            {Object.entries(vSchema.categorical).map(([col, opts]) => (
              <div key={col} className="flex flex-col gap-1">
                <label className="text-[11px] font-semibold text-slate-600 dark:text-gray-400">
                  {col}
                </label>
                <select
                  value={formValues[col] ?? opts[0]}
                  onChange={(e) => handleFieldChange(col, e.target.value, false)}
                  className="rounded-lg px-2.5 py-2 text-xs bg-slate-50 border border-slate-200 text-slate-900 dark:bg-dark-surface dark:border-dark-border dark:text-gray-200 focus:outline-none focus:border-emerald-500"
                >
                  {opts.map((opt) => (
                    <option key={opt} value={opt}>
                      {opt}
                    </option>
                  ))}
                </select>
              </div>
            ))}
          </div>

          {/* Numeric Inputs */}
          <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 gap-3 pt-2 border-t border-slate-100 dark:border-dark-border/60">
            {Object.entries(vSchema.numeric).map(([col, bounds]) => (
              <div key={col} className="flex flex-col gap-1">
                <label className="text-[11px] font-semibold text-slate-600 dark:text-gray-400 truncate">
                  {col}
                </label>
                <input
                  type="number"
                  min={bounds.min}
                  max={bounds.max}
                  step={1}
                  value={formValues[col] ?? bounds.min}
                  onChange={(e) => handleFieldChange(col, e.target.value, true)}
                  className="rounded-lg px-2.5 py-1.5 text-xs bg-slate-50 border border-slate-200 text-slate-900 dark:bg-dark-surface dark:border-dark-border dark:text-gray-200 focus:outline-none focus:border-emerald-500"
                />
              </div>
            ))}
          </div>

          <div className="flex items-center justify-end gap-3 pt-3 border-t border-slate-200 dark:border-dark-border">
            <button
              type="button"
              onClick={onClose}
              className="px-4 py-2 rounded-xl text-xs font-semibold text-slate-600 dark:text-gray-300 hover:bg-slate-100 dark:hover:bg-dark-card transition-colors"
            >
              Close
            </button>
            <button
              type="submit"
              disabled={isCalculating}
              className="px-5 py-2 rounded-xl text-xs font-bold bg-emerald-500 hover:bg-emerald-600 text-white shadow-lg shadow-emerald-500/20 transition-all disabled:opacity-60"
            >
              {isCalculating ? 'Calculating Estimate...' : 'Estimate MonthlyIncome'}
            </button>
          </div>
        </form>

        {prediction && (
          <div className="mt-6 rounded-2xl p-5 bg-emerald-50 border border-emerald-200 dark:bg-emerald-950/30 dark:border-emerald-500/30 space-y-3">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2 text-xs font-bold text-emerald-700 dark:text-emerald-400">
                <CheckCircle2 className="h-4 w-4" />
                Estimated MonthlyIncome ({prediction.variant} variant · {prediction.period})
              </div>
              <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-white/80 dark:bg-dark-card border border-emerald-200 dark:border-emerald-500/30 text-slate-600 dark:text-gray-300">
                {prediction.source === 'api'
                  ? 'Live API'
                  : 'Mock Fallback (Spring Boot backend pending)'}
              </span>
            </div>
            <div className="grid grid-cols-3 gap-4 text-center">
              <div>
                <div className="text-[11px] text-slate-500 dark:text-gray-400">Low</div>
                <div className="text-xl font-bold text-slate-900 dark:text-white">
                  {prediction.low.toLocaleString()}
                </div>
              </div>
              <div className="rounded-xl py-2 bg-white dark:bg-dark-card border border-emerald-200 dark:border-emerald-500/30">
                <div className="text-[11px] text-emerald-600 dark:text-emerald-400 font-semibold">
                  Estimate
                </div>
                <div className="text-2xl font-extrabold text-emerald-700 dark:text-emerald-300">
                  {prediction.estimate.toLocaleString()}
                </div>
              </div>
              <div>
                <div className="text-[11px] text-slate-500 dark:text-gray-400">High</div>
                <div className="text-xl font-bold text-slate-900 dark:text-white">
                  {prediction.high.toLocaleString()}
                </div>
              </div>
            </div>
            <p className="text-[11px] text-slate-500 dark:text-gray-400">
              {META.currencyNote} Range uses out-of-fold CV log-residual percentiles (25th–75th).
            </p>
          </div>
        )}
      </div>
    </div>
  );
}
