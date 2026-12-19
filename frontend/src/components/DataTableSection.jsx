import React, { useMemo, useState } from 'react';
import { Search, Sparkles } from 'lucide-react';
import { SAMPLE_EMPLOYEES, META } from '../data/mockData';

export default function DataTableSection({ onOpenPredictor }) {
  const [query, setQuery] = useState('');
  const [deptFilter, setDeptFilter] = useState('All');

  const departments = ['All', 'Research & Development', 'Sales', 'Human Resources'];

  const filteredRows = useMemo(() => {
    return SAMPLE_EMPLOYEES.filter((row) => {
      const matchesDept = deptFilter === 'All' || row.department === deptFilter;
      const q = query.trim().toLowerCase();
      const matchesQuery =
        !q ||
        row.jobRole.toLowerCase().includes(q) ||
        row.department.toLowerCase().includes(q) ||
        row.id.toLowerCase().includes(q);
      return matchesDept && matchesQuery;
    });
  }, [query, deptFilter]);

  return (
    <div className="space-y-6">
      <div className="rounded-2xl p-6 bg-white border border-slate-200 dark:bg-dark-card dark:border-dark-border shadow-xs flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-lg font-bold text-slate-900 dark:text-white">
            IBM HR Employee Sample Table
          </h2>
          <p className="text-xs text-slate-500 dark:text-gray-400 mt-0.5">
            Showing {filteredRows.length} of {SAMPLE_EMPLOYEES.length} anonymized sample records from the {META.totalEmployees.toLocaleString()}-row IBM HR Analytics cohort. {META.currencyNote}
          </p>
        </div>
        <button
          onClick={onOpenPredictor}
          className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl text-xs font-bold bg-emerald-500 hover:bg-emerald-600 text-white shadow-sm w-fit"
        >
          <Sparkles className="h-3.5 w-3.5" />
          Estimate Income
        </button>
      </div>

      <div className="rounded-2xl p-4 bg-white border border-slate-200 dark:bg-dark-card dark:border-dark-border shadow-xs flex flex-col sm:flex-row gap-3 items-stretch sm:items-center justify-between">
        <div className="relative flex-1 max-w-md">
          <Search className="h-3.5 w-3.5 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Filter by role, department, or ID..."
            className="w-full pl-9 pr-3 py-2 rounded-xl text-xs bg-slate-50 border border-slate-200 text-slate-900 dark:bg-dark-surface dark:border-dark-border dark:text-gray-200 focus:outline-none focus:border-emerald-500"
          />
        </div>
        <div className="flex flex-wrap gap-2">
          {departments.map((d) => (
            <button
              key={d}
              onClick={() => setDeptFilter(d)}
              className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition-colors ${
                deptFilter === d
                  ? 'bg-emerald-500 text-white'
                  : 'bg-slate-100 text-slate-600 hover:bg-slate-200 dark:bg-dark-surface dark:text-gray-300'
              }`}
            >
              {d}
            </button>
          ))}
        </div>
      </div>

      <div className="rounded-2xl bg-white border border-slate-200 dark:bg-dark-card dark:border-dark-border shadow-xs overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-50 dark:bg-dark-surface border-b border-slate-200 dark:border-dark-border text-slate-500 dark:text-gray-400">
              <tr>
                <th className="py-3 px-4">ID</th>
                <th className="py-3 px-4">Department</th>
                <th className="py-3 px-4">JobRole</th>
                <th className="py-3 px-3">Level</th>
                <th className="py-3 px-3">Age</th>
                <th className="py-3 px-3">Exp (y)</th>
                <th className="py-3 px-3">OverTime</th>
                <th className="py-3 px-3">Travel</th>
                <th className="py-3 px-4 text-right">MonthlyIncome</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 dark:divide-dark-border/60">
              {filteredRows.map((row) => (
                <tr key={row.id} className="hover:bg-slate-50/70 dark:hover:bg-dark-surface/60">
                  <td className="py-2.5 px-4 font-mono text-slate-500 dark:text-gray-400">{row.id}</td>
                  <td className="py-2.5 px-4 text-slate-800 dark:text-gray-200">{row.department}</td>
                  <td className="py-2.5 px-4 font-medium text-slate-900 dark:text-white">{row.jobRole}</td>
                  <td className="py-2.5 px-3 font-mono">{row.jobLevel}</td>
                  <td className="py-2.5 px-3 font-mono">{row.age}</td>
                  <td className="py-2.5 px-3 font-mono">{row.totalWorkingYears}</td>
                  <td className="py-2.5 px-3">{row.overTime}</td>
                  <td className="py-2.5 px-3 text-slate-600 dark:text-gray-400">{row.businessTravel}</td>
                  <td className="py-2.5 px-4 text-right font-bold text-emerald-600 dark:text-emerald-400">
                    {row.monthlyIncome.toLocaleString()}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
