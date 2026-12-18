import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { SectionPlaceholderPage } from '@/components/common/SectionPlaceholderPage';
import { CreditReadinessPage } from '@/pages/credit-readiness/CreditReadinessPage';
import { DashboardPage } from '@/pages/dashboard/DashboardPage';
import { DataUploadPage } from '@/pages/data-upload/DataUploadPage';
import { EarlyWarningsPage } from '@/pages/risk-monitoring/EarlyWarningsPage';

export function AppRouter() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Navigate to="/dashboard" replace />} />
        <Route path="/dashboard" element={<DashboardPage />} />
        <Route path="/data-upload" element={<DataUploadPage />} />
        <Route path="/credit-readiness" element={<CreditReadinessPage />} />
        <Route path="/early-warnings" element={<EarlyWarningsPage />} />

        <Route
          path="/financial-analytics"
          element={
            <SectionPlaceholderPage
              sectionLabel="Business Intelligence"
              pageLabel="Financial Analytics"
              description="Detailed revenue, expense breakdown, and margin trend analysis."
            />
          }
        />
        <Route
          path="/cash-flow"
          element={
            <SectionPlaceholderPage
              sectionLabel="Business Intelligence"
              pageLabel="Cash Flow Analysis"
              description="Monthly cash inflows, outflows, and net cash movement ledger."
            />
          }
        />
        <Route
          path="/revenue-forecast"
          element={
            <SectionPlaceholderPage
              sectionLabel="Business Intelligence"
              pageLabel="Revenue Forecast"
              description="Baseline weighted moving average forecast with clear history limits."
            />
          }
        />
        <Route
          path="/working-capital"
          element={
            <SectionPlaceholderPage
              sectionLabel="Business Intelligence"
              pageLabel="Working Capital"
              description="Receivables, inventory valuation, DSO, and working-capital proxy."
            />
          }
        />
        <Route
          path="/risk-monitoring"
          element={<EarlyWarningsPage />}
        />
        <Route
          path="/ai-advisor"
          element={
            <SectionPlaceholderPage
              sectionLabel="Intelligence"
              pageLabel="AI Business Advisor"
              description="Actionable recommendations derived from verified backend financial metrics."
            />
          }
        />
        <Route
          path="/what-if-simulator"
          element={
            <SectionPlaceholderPage
              sectionLabel="Intelligence"
              pageLabel="What-if Simulator"
              description="Compare baseline vs. simulated revenue, expense, and collection assumptions."
            />
          }
        />
        <Route
          path="/reports"
          element={
            <SectionPlaceholderPage
              sectionLabel="Management"
              pageLabel="Financial Reports"
              description="Downloadable MSME Pulse financial health summaries and snapshots."
            />
          }
        />
        <Route
          path="/business-profile"
          element={
            <SectionPlaceholderPage
              sectionLabel="Management"
              pageLabel="Business Profile"
              description="Manage MSME business identity, currency, and financial-year start."
            />
          }
        />
        <Route path="*" element={<Navigate to="/dashboard" replace />} />
      </Routes>
    </BrowserRouter>
  );
}
