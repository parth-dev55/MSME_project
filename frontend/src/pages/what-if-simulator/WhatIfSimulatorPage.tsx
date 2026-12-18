import { useState } from 'react';
import { ArrowLeft, RefreshCw } from 'lucide-react';
import { Link } from 'react-router-dom';
import { AppLayout } from '@/components/layout/AppLayout';
import { useDemoWorkspace } from '@/context/DemoWorkspaceContext';
import { httpClient } from '@/services/api/httpClient';
import { formatInr } from '@/utils/formatters';

interface SimSnapshot {
  revenue: number;
  expenses: number;
  netCashMovement: number;
  outstandingReceivables: number;
  inventoryValue: number;
  workingCapitalProxy: number;
  estimatedReadinessScore: number | null;
}

interface SimResult {
  isSimulated: boolean;
  baseline: SimSnapshot;
  scenario: SimSnapshot;
  delta: {
    revenueDelta: number;
    expenseDelta: number;
    netCashDelta: number;
    receivablesDelta: number;
    workingCapitalDelta: number;
    scoreDelta: number;
  };
  notes: string[];
}

export function WhatIfSimulatorPage() {
  const { selectedBusiness, dateRange, apiConnected } = useDemoWorkspace();
  const [revPct, setRevPct] = useState(10);
  const [expPct, setExpPct] = useState(-5);
  const [collPct, setCollPct] = useState(30);
  const [invPct, setInvPct] = useState(0);
  const [result, setResult] = useState<SimResult | null>(null);
  const [running, setRunning] = useState(false);

  const runScenario = async () => {
    setRunning(true);
    try {
      if (apiConnected) {
        const { data } = await httpClient.post<SimResult>(
          `/businesses/${selectedBusiness.id}/scenarios`,
          {
            revenueChangePercent: revPct,
            expenseChangePercent: expPct,
            collectionImprovementPercent: collPct,
            inventoryChangePercent: invPct,
          },
          { params: { from: dateRange.from, to: dateRange.to } }
        );
        setResult(data);
      } else {
        const baseRev = 2480000;
        const baseExp = 1620000;
        const baseRec = 425000;
        const baseInv = 815000;
        const simRev = Math.round(baseRev * (1 + revPct / 100));
        const simExp = Math.round(baseExp * (1 + expPct / 100));
        const simRec = Math.max(0, Math.round(baseRec * (1 - collPct / 100)));
        const simInv = Math.max(0, Math.round(baseInv * (1 + invPct / 100)));
        const released = baseRec - simRec;
        const simNet = simRev - simExp + released;
        const baseNet = baseRev - baseExp;
        const baseWc = baseRec + baseInv;
        const simWc = simRec + simInv;

        setResult({
          isSimulated: true,
          baseline: {
            revenue: baseRev,
            expenses: baseExp,
            netCashMovement: baseNet,
            outstandingReceivables: baseRec,
            inventoryValue: baseInv,
            workingCapitalProxy: baseWc,
            estimatedReadinessScore: 76,
          },
          scenario: {
            revenue: simRev,
            expenses: simExp,
            netCashMovement: simNet,
            outstandingReceivables: simRec,
            inventoryValue: simInv,
            workingCapitalProxy: simWc,
            estimatedReadinessScore: Math.min(100, 76 + (simNet > baseNet ? 4 : -4)),
          },
          delta: {
            revenueDelta: simRev - baseRev,
            expenseDelta: simExp - baseExp,
            netCashDelta: simNet - baseNet,
            receivablesDelta: simRec - baseRec,
            workingCapitalDelta: simWc - baseWc,
            scoreDelta: simNet > baseNet ? 4 : -4,
          },
          notes: ['Simulated offline preview — original historical records remain untouched.'],
        });
      }
    } finally {
      setRunning(false);
    }
  };

  return (
    <AppLayout sectionLabel="Intelligence" pageLabel="What-if Simulator">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">
            What-if Scenario Simulator
          </h1>
          <p className="mt-1 text-sm text-slate-500">
            Test revenue, expense, and receivable collection changes without
            modifying historical records for {selectedBusiness.name}.
          </p>
        </div>
        <Link
          to="/dashboard"
          className="inline-flex items-center gap-2 self-start rounded-lg border border-slate-200 bg-white px-4 py-2 text-sm font-medium text-slate-700 shadow-sm hover:bg-slate-50"
        >
          <ArrowLeft className="h-4 w-4" />
          Back to Overview
        </Link>
      </div>

      <div className="mt-6 grid grid-cols-1 gap-6 lg:grid-cols-12">
        <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm lg:col-span-5">
          <h2 className="text-base font-semibold text-slate-900">
            Assumptions
          </h2>
          <div className="mt-4 space-y-4 text-xs">
            <label className="block">
              <div className="flex justify-between font-medium text-slate-700">
                <span>Revenue Change (%)</span>
                <span className="text-blue-700">{revPct}%</span>
              </div>
              <input
                type="range"
                min={-40}
                max={60}
                value={revPct}
                onChange={(e) => setRevPct(Number(e.target.value))}
                className="mt-2 w-full accent-blue-600"
              />
            </label>

            <label className="block">
              <div className="flex justify-between font-medium text-slate-700">
                <span>Expense Change (%)</span>
                <span className="text-amber-700">{expPct}%</span>
              </div>
              <input
                type="range"
                min={-40}
                max={60}
                value={expPct}
                onChange={(e) => setExpPct(Number(e.target.value))}
                className="mt-2 w-full accent-amber-600"
              />
            </label>

            <label className="block">
              <div className="flex justify-between font-medium text-slate-700">
                <span>Receivables Collection Improvement (%)</span>
                <span className="text-emerald-700">{collPct}%</span>
              </div>
              <input
                type="range"
                min={-30}
                max={80}
                value={collPct}
                onChange={(e) => setCollPct(Number(e.target.value))}
                className="mt-2 w-full accent-emerald-600"
              />
            </label>

            <label className="block">
              <div className="flex justify-between font-medium text-slate-700">
                <span>Inventory Adjustment (%)</span>
                <span className="text-slate-700">{invPct}%</span>
              </div>
              <input
                type="range"
                min={-40}
                max={40}
                value={invPct}
                onChange={(e) => setInvPct(Number(e.target.value))}
                className="mt-2 w-full accent-slate-600"
              />
            </label>
          </div>

          <button
            type="button"
            disabled={running}
            onClick={() => void runScenario()}
            className="mt-6 inline-flex w-full items-center justify-center gap-2 rounded-lg bg-blue-600 px-4 py-2.5 text-sm font-semibold text-white shadow-sm hover:bg-blue-700"
          >
            <RefreshCw className="h-4 w-4" />
            {running ? 'Simulating...' : 'Run What-if Simulation'}
          </button>
        </section>

        <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm lg:col-span-7">
          <div className="flex items-center justify-between">
            <h2 className="text-base font-semibold text-slate-900">
              Baseline vs Simulated Comparison
            </h2>
            <span className="rounded-full bg-purple-100 px-2.5 py-0.5 text-xs font-semibold text-purple-700">
              Simulated Output
            </span>
          </div>

          {!result ? (
            <div className="mt-8 rounded-xl border border-dashed border-slate-200 bg-slate-50/50 p-8 text-center text-sm text-slate-500">
              Adjust sliders on the left and click{' '}
              <strong>Run What-if Simulation</strong> to compare baseline vs
              scenario metrics.
            </div>
          ) : (
            <div className="mt-4 overflow-x-auto">
              <table className="w-full text-left text-sm">
                <thead>
                  <tr className="border-b border-slate-200 text-xs uppercase text-slate-500">
                    <th className="py-2 pr-3">Metric</th>
                    <th className="py-2 pr-3">Baseline</th>
                    <th className="py-2 pr-3">Scenario (Simulated)</th>
                    <th className="py-2">Difference</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  <tr>
                    <td className="py-2.5 pr-3 font-medium">Revenue</td>
                    <td className="py-2.5 pr-3">{formatInr(Number(result.baseline.revenue))}</td>
                    <td className="py-2.5 pr-3 font-semibold">{formatInr(Number(result.scenario.revenue))}</td>
                    <td className="py-2.5 text-blue-700">{formatInr(Number(result.delta.revenueDelta), true)}</td>
                  </tr>
                  <tr>
                    <td className="py-2.5 pr-3 font-medium">Expenses</td>
                    <td className="py-2.5 pr-3">{formatInr(Number(result.baseline.expenses))}</td>
                    <td className="py-2.5 pr-3 font-semibold">{formatInr(Number(result.scenario.expenses))}</td>
                    <td className="py-2.5 text-amber-700">{formatInr(Number(result.delta.expenseDelta), true)}</td>
                  </tr>
                  <tr>
                    <td className="py-2.5 pr-3 font-medium">Net Cash Movement</td>
                    <td className="py-2.5 pr-3">{formatInr(Number(result.baseline.netCashMovement))}</td>
                    <td className="py-2.5 pr-3 font-semibold text-emerald-700">{formatInr(Number(result.scenario.netCashMovement))}</td>
                    <td className="py-2.5 font-semibold text-emerald-700">{formatInr(Number(result.delta.netCashDelta), true)}</td>
                  </tr>
                  <tr>
                    <td className="py-2.5 pr-3 font-medium">Pending Receivables</td>
                    <td className="py-2.5 pr-3">{formatInr(Number(result.baseline.outstandingReceivables))}</td>
                    <td className="py-2.5 pr-3 font-semibold">{formatInr(Number(result.scenario.outstandingReceivables))}</td>
                    <td className="py-2.5 text-slate-700">{formatInr(Number(result.delta.receivablesDelta), true)}</td>
                  </tr>
                  <tr>
                    <td className="py-2.5 pr-3 font-medium">Indicative Score</td>
                    <td className="py-2.5 pr-3">{result.baseline.estimatedReadinessScore ?? 'N/A'} / 100</td>
                    <td className="py-2.5 pr-3 font-semibold">{result.scenario.estimatedReadinessScore ?? 'N/A'} / 100</td>
                    <td className="py-2.5 font-semibold text-blue-700">
                      {result.delta.scoreDelta >= 0 ? `+${result.delta.scoreDelta}` : result.delta.scoreDelta}
                    </td>
                  </tr>
                </tbody>
              </table>
              <div className="mt-4 space-y-1 text-xs text-slate-500">
                {result.notes.map((n) => (
                  <p key={n}>• {n}</p>
                ))}
              </div>
            </div>
          )}
        </section>
      </div>
    </AppLayout>
  );
}
