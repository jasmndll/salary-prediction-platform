import React from 'react';
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
} from 'recharts';
import { ArrowUpRight, Sparkles, Layers, TrendingUp, Users, ShieldCheck } from 'lucide-react';
import {
  META,
  MODELS,
  BY_DEPARTMENT,
  BY_JOB_LEVEL,
  EXPERIENCE_PROGRESSION,
  BY_OVERTIME,
} from '../data/mockData';

export default function OverviewDashboard({
  onOpenPredictor,
  onGoToDataTable,
  onGoToStatistics,
}) {
  const bench = MODELS.benchmark.metrics;
  const prof = MODELS.profile.metrics;

  return (
    <div className="space-y-6">
      {/* Header Banner */}
      <div className="rounded-2xl p-6 bg-gradient-to-r from-emerald-50 via-white to-white dark:from-emerald-950/35 dark:via-dark-card dark:to-dark-card border border-emerald-200 dark:border-emerald-500/20 flex flex-col md:flex-row md:items-center justify-between gap-4 shadow-xs">
        <div>
          <div className="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full text-[11px] font-semibold bg-emerald-100 text-emerald-800 dark:bg-emerald-500/10 dark:text-emerald-400 mb-2">
            <ShieldCheck className="h-3.5 w-3.5" />
            Project 17 · IBM HR Analytics Employee Salary Prediction
          </div>
          <h1 className="text-2xl font-bold text-slate-900 dark:text-white">
            Compensation Overview & Model Benchmarks
          </h1>
          <p className="text-xs text-slate-500 dark:text-gray-400 mt-1">
            Trained on {META.trainRows.toLocaleString()} employees and evaluated on {META.testRows.toLocaleString()} holdout records using Random Forest pipelines. {META.currencyNote}
          </p>
        </div>
        <div className="flex items-center gap-2">
          <button
            onClick={onOpenPredictor}
            className="inline-flex items-center gap-1.5 px-4 py-2.5 rounded-xl bg-emerald-500 hover:bg-emerald-600 text-white text-xs font-bold shadow-lg shadow-emerald-500/20"
          >
            <Sparkles className="h-3.5 w-3.5" />
            Predict MonthlyIncome
          </button>
          <button
            onClick={onGoToStatistics}
            className="inline-flex items-center gap-1 px-4 py-2.5 rounded-xl bg-white dark:bg-dark-surface border border-slate-200 dark:border-dark-border text-xs font-semibold text-slate-700 dark:text-gray-200 hover:border-emerald-400"
          >
            Insights <ArrowUpRight className="h-3.5 w-3.5" />
          </button>
        </div>
      </div>

      {/* KPI Row */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="rounded-2xl p-5 bg-white border border-slate-200 dark:bg-dark-card dark:border-dark-border shadow-xs">
          <div className="flex items-center justify-between text-xs text-slate-500 dark:text-gray-400">
            <span>Total Employees</span>
            <Users className="h-4 w-4 text-emerald-500" />
          </div>
          <div className="text-2xl font-bold text-slate-900 dark:text-white mt-2">
            {META.totalEmployees.toLocaleString()}
          </div>
          <div className="text-[11px] text-slate-500 dark:text-gray-400 mt-1">
            {META.trainRows} train / {META.testRows} test
          </div>
        </div>

        <div className="rounded-2xl p-5 bg-white border border-slate-200 dark:bg-dark-card dark:border-dark-border shadow-xs">
          <div className="flex items-center justify-between text-xs text-slate-500 dark:text-gray-400">
            <span>Median MonthlyIncome</span>
            <TrendingUp className="h-4 w-4 text-emerald-500" />
          </div>
          <div className="text-2xl font-bold text-slate-900 dark:text-white mt-2">
            {META.medianIncome.toLocaleString()}
          </div>
          <div className="text-[11px] text-slate-500 dark:text-gray-400 mt-1">
            Range {META.minIncome.toLocaleString()} – {META.maxIncome.toLocaleString()}
          </div>
        </div>

        <div className="rounded-2xl p-5 bg-white border border-slate-200 dark:bg-dark-card dark:border-dark-border shadow-xs">
          <div className="flex items-center justify-between text-xs text-slate-500 dark:text-gray-400">
            <span>Benchmark Test R²</span>
            <Layers className="h-4 w-4 text-emerald-500" />
          </div>
          <div className="text-2xl font-bold text-emerald-600 dark:text-emerald-400 mt-2">
            {bench.test_r2.toFixed(4)}
          </div>
          <div className="text-[11px] text-slate-500 dark:text-gray-400 mt-1">
            MAE {bench.test_mae.toFixed(1)} · Coverage {bench.coverage_pct.toFixed(1)}%
          </div>
        </div>

        <div className="rounded-2xl p-5 bg-white border border-slate-200 dark:bg-dark-card dark:border-dark-border shadow-xs">
          <div className="flex items-center justify-between text-xs text-slate-500 dark:text-gray-400">
            <span>Profile Test R²</span>
            <Layers className="h-4 w-4 text-teal-500" />
          </div>
          <div className="text-2xl font-bold text-teal-600 dark:text-teal-400 mt-2">
            {prof.test_r2.toFixed(4)}
          </div>
          <div className="text-[11px] text-slate-500 dark:text-gray-400 mt-1">
            MAE {prof.test_mae.toFixed(1)} · Coverage {prof.coverage_pct.toFixed(1)}%
          </div>
        </div>
      </div>

      {/* Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="rounded-2xl p-6 bg-white border border-slate-200 dark:bg-dark-card dark:border-dark-border shadow-xs">
          <h3 className="text-sm font-bold text-slate-900 dark:text-white mb-1">
            Median MonthlyIncome by Experience
          </h3>
          <p className="text-xs text-slate-500 dark:text-gray-400 mb-4">
            TotalWorkingYears bins across all {META.totalEmployees.toLocaleString()} employees
          </p>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={EXPERIENCE_PROGRESSION}>
                <CartesianGrid strokeDasharray="3 3" stroke="#33415533" />
                <XAxis dataKey="label" tick={{ fontSize: 11 }} />
                <YAxis tick={{ fontSize: 11 }} />
                <Tooltip />
                <Bar dataKey="medianIncome" fill="#10b981" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="rounded-2xl p-6 bg-white border border-slate-200 dark:bg-dark-card dark:border-dark-border shadow-xs">
          <h3 className="text-sm font-bold text-slate-900 dark:text-white mb-1">
            Median MonthlyIncome by JobLevel
          </h3>
          <p className="text-xs text-slate-500 dark:text-gray-400 mb-4">
            Internal grade progression (Levels 1–5)
          </p>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={BY_JOB_LEVEL}>
                <CartesianGrid strokeDasharray="3 3" stroke="#33415533" />
                <XAxis dataKey="JobLevel" tick={{ fontSize: 11 }} />
                <YAxis tick={{ fontSize: 11 }} />
                <Tooltip />
                <Bar dataKey="median" fill="#14b8a6" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Department & OverTime Summary */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="rounded-2xl p-6 bg-white border border-slate-200 dark:bg-dark-card dark:border-dark-border shadow-xs space-y-3">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-bold text-slate-900 dark:text-white">
              Department Summary
            </h3>
            <button
              onClick={onGoToDataTable}
              className="text-xs font-semibold text-emerald-600 dark:text-emerald-400 hover:underline"
            >
              View sample table
            </button>
          </div>
          {BY_DEPARTMENT.map((d) => (
            <div
              key={d.Department}
              className="flex items-center justify-between p-3 rounded-xl bg-slate-50 dark:bg-dark-surface border border-slate-200 dark:border-dark-border text-xs"
            >
              <div>
                <div className="font-bold text-slate-900 dark:text-white">{d.Department}</div>
                <div className="text-[11px] text-slate-500 dark:text-gray-400">{d.count} employees</div>
              </div>
              <div className="text-right">
                <div className="font-bold text-emerald-600 dark:text-emerald-400">
                  {Math.round(d.median).toLocaleString()}
                </div>
                <div className="text-[10px] text-slate-400">Median</div>
              </div>
            </div>
          ))}
        </div>

        <div className="rounded-2xl p-6 bg-white border border-slate-200 dark:bg-dark-card dark:border-dark-border shadow-xs space-y-3">
          <h3 className="text-sm font-bold text-slate-900 dark:text-white">
            Compensation by OverTime
          </h3>
          {BY_OVERTIME.map((o) => (
            <div
              key={o.OverTime}
              className="flex items-center justify-between p-3 rounded-xl bg-slate-50 dark:bg-dark-surface border border-slate-200 dark:border-dark-border text-xs"
            >
              <div>
                <div className="font-bold text-slate-900 dark:text-white">OverTime: {o.OverTime}</div>
                <div className="text-[11px] text-slate-500 dark:text-gray-400">{o.count} employees</div>
              </div>
              <div className="text-right">
                <div className="font-bold text-teal-600 dark:text-teal-400">
                  {Math.round(o.median).toLocaleString()}
                </div>
                <div className="text-[10px] text-slate-400">Median</div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
