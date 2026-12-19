import React from 'react';
import { Award } from 'lucide-react';
import {
  META,
  MODELS,
  CAREER_PERSONAS,
  ASSOCIATION_RULES,
  BY_JOB_ROLE,
} from '../data/mockData';

export default function StatisticsSection({ onOpenPredictor }) {
  const bench = MODELS.benchmark;
  const prof = MODELS.profile;

  return (
    <div className="space-y-8">
      <div className="rounded-2xl p-6 bg-gradient-to-r from-emerald-50 via-white to-white dark:from-emerald-950/40 dark:via-dark-card dark:to-dark-card border border-emerald-200 dark:border-emerald-500/20 flex flex-col md:flex-row md:items-center justify-between gap-4 shadow-xs">
        <div>
          <div className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold bg-emerald-100 text-emerald-800 dark:bg-emerald-500/10 dark:text-emerald-400 border border-emerald-200 dark:border-emerald-500/20 mb-2">
            <Award className="h-3.5 w-3.5" />
            IBM HR Analytics Diagnostics
          </div>
          <h2 className="text-xl font-bold text-slate-900 dark:text-white">
            Career Personas, Association Rules & Model Diagnostics
          </h2>
          <p className="text-xs text-slate-500 dark:text-gray-400 mt-1 max-w-2xl">
            Real aggregates from {META.totalEmployees.toLocaleString()} IBM HR employees ({META.trainRows} train / {META.testRows} test). {META.currencyNote}
          </p>
        </div>
        <button
          onClick={onOpenPredictor}
          className="px-4 py-2.5 rounded-xl font-semibold text-xs bg-emerald-500 hover:bg-emerald-600 text-white transition-all shadow-lg shadow-emerald-500/20 w-fit"
        >
          Open Salary Estimator
        </button>
      </div>

      {/* Model Variant Comparison Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {[
          { title: 'Benchmark Variant (with JobLevel)', data: bench },
          { title: 'Profile Variant (without JobLevel)', data: prof },
        ].map(({ title, data }) => (
          <div
            key={title}
            className="rounded-2xl p-5 bg-white border border-slate-200 dark:bg-dark-card dark:border-dark-border shadow-xs space-y-3"
          >
            <div className="flex items-center justify-between">
              <h3 className="text-sm font-bold text-slate-900 dark:text-white">{title}</h3>
              <span className="text-[10px] px-2 py-0.5 rounded bg-emerald-500/10 text-emerald-600 dark:text-emerald-400 font-semibold">
                {data.name}
              </span>
            </div>
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
              <div>
                <div className="text-slate-400 text-[10px]">Test R²</div>
                <div className="font-bold text-slate-900 dark:text-white">{data.metrics.test_r2.toFixed(4)}</div>
              </div>
              <div>
                <div className="text-slate-400 text-[10px]">Test MAE</div>
                <div className="font-bold text-slate-900 dark:text-white">{data.metrics.test_mae.toFixed(1)}</div>
              </div>
              <div>
                <div className="text-slate-400 text-[10px]">Test RMSE</div>
                <div className="font-bold text-slate-900 dark:text-white">{data.metrics.test_rmse.toFixed(1)}</div>
              </div>
              <div>
                <div className="text-slate-400 text-[10px]">Coverage</div>
                <div className="font-bold text-emerald-600 dark:text-emerald-400">{data.metrics.coverage_pct.toFixed(1)}%</div>
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Career Personas */}
      <div className="rounded-2xl p-6 bg-white border border-slate-200 dark:bg-dark-card dark:border-dark-border shadow-xs space-y-4">
        <div>
          <h3 className="text-base font-bold text-slate-900 dark:text-white">K-Means Career Personas</h3>
          <p className="text-xs text-slate-500 dark:text-gray-400 mt-0.5">
            Clustered on non-pay career attributes (fit on training split only)
          </p>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          {CAREER_PERSONAS.map((p) => (
            <div
              key={p.CareerPersona}
              className="rounded-xl p-4 bg-slate-50 border border-slate-200 dark:bg-dark-surface dark:border-dark-border space-y-2"
            >
              <div className="flex items-center justify-between">
                <span className="text-xs font-bold text-slate-900 dark:text-white">{p.CareerPersona}</span>
                <span className="text-[10px] text-slate-500 dark:text-gray-400">n = {p.Employee_Count}</span>
              </div>
              <div className="text-lg font-bold text-emerald-600 dark:text-emerald-400">
                {Math.round(p.Median_MonthlyIncome).toLocaleString()}
              </div>
              <div className="text-[11px] text-slate-500 dark:text-gray-400 space-y-0.5">
                <div>Age: {p.Mean_Age} · Exp: {p.Mean_TotalWorkingYears}y</div>
                <div>Tenure: {p.Mean_YearsAtCompany}y · Cos: {p.Mean_NumCompaniesWorked}</div>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Top Association Rules */}
      <div className="rounded-2xl p-6 bg-white border border-slate-200 dark:bg-dark-card dark:border-dark-border shadow-xs space-y-4">
        <div>
          <h3 className="text-base font-bold text-slate-900 dark:text-white">
            Top Association Rules → HighIncome
          </h3>
          <p className="text-xs text-slate-500 dark:text-gray-400 mt-0.5">
            Apriori rules (top tertile income on training set, sorted by lift)
          </p>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="border-b border-slate-200 dark:border-dark-border text-slate-500 dark:text-gray-400">
              <tr>
                <th className="py-2 pr-4">Antecedents</th>
                <th className="py-2 px-3">Support</th>
                <th className="py-2 px-3">Confidence</th>
                <th className="py-2 pl-3">Lift</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 dark:divide-dark-border/60">
              {ASSOCIATION_RULES.slice(0, 10).map((r, i) => (
                <tr key={i}>
                  <td className="py-2 pr-4 text-slate-800 dark:text-gray-200">{r.antecedents}</td>
                  <td className="py-2 px-3 font-mono">{r.support.toFixed(4)}</td>
                  <td className="py-2 px-3 font-mono">{r.confidence.toFixed(4)}</td>
                  <td className="py-2 pl-3 font-mono font-bold text-emerald-600 dark:text-emerald-400">
                    {r.lift.toFixed(2)}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Income by JobRole */}
      <div className="rounded-2xl p-6 bg-white border border-slate-200 dark:bg-dark-card dark:border-dark-border shadow-xs space-y-4">
        <h3 className="text-base font-bold text-slate-900 dark:text-white">Median MonthlyIncome by JobRole</h3>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
          {BY_JOB_ROLE.map((role, idx) => (
            <div
              key={role.JobRole}
              className="rounded-xl p-3 bg-slate-50 border border-slate-200 dark:bg-dark-surface dark:border-dark-border flex items-center justify-between"
            >
              <div>
                <div className="text-xs font-bold text-slate-900 dark:text-white">
                  #{idx + 1} {role.JobRole}
                </div>
                <div className="text-[10px] text-slate-500 dark:text-gray-400">{role.count} employees</div>
              </div>
              <div className="text-xs font-bold text-emerald-600 dark:text-emerald-400">
                {Math.round(role.median).toLocaleString()}
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
