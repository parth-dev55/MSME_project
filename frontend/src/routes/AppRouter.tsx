import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { AiAdvisorPage } from '@/pages/ai-advisor/AiAdvisorPage';
import { AuthPage } from '@/pages/auth/AuthPage';
import { BusinessProfilePage } from '@/pages/business-profile/BusinessProfilePage';
import { CashFlowPage } from '@/pages/cash-flow/CashFlowPage';
import { CreditReadinessPage } from '@/pages/credit-readiness/CreditReadinessPage';
import { DashboardPage } from '@/pages/dashboard/DashboardPage';
import { DataUploadPage } from '@/pages/data-upload/DataUploadPage';
import { FinancialAnalyticsPage } from '@/pages/financial-analytics/FinancialAnalyticsPage';
import { ReportsPage } from '@/pages/reports/ReportsPage';
import { RevenueForecastPage } from '@/pages/revenue-forecast/RevenueForecastPage';
import { EarlyWarningsPage } from '@/pages/risk-monitoring/EarlyWarningsPage';
import { WhatIfSimulatorPage } from '@/pages/what-if-simulator/WhatIfSimulatorPage';
import { WorkingCapitalPage } from '@/pages/working-capital/WorkingCapitalPage';

export function AppRouter() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Navigate to="/dashboard" replace />} />
        <Route path="/auth" element={<AuthPage />} />
        <Route path="/dashboard" element={<DashboardPage />} />
        <Route path="/financial-analytics" element={<FinancialAnalyticsPage />} />
        <Route path="/cash-flow" element={<CashFlowPage />} />
        <Route path="/revenue-forecast" element={<RevenueForecastPage />} />
        <Route path="/working-capital" element={<WorkingCapitalPage />} />
        <Route path="/credit-readiness" element={<CreditReadinessPage />} />
        <Route path="/risk-monitoring" element={<EarlyWarningsPage />} />
        <Route path="/early-warnings" element={<EarlyWarningsPage />} />
        <Route path="/ai-advisor" element={<AiAdvisorPage />} />
        <Route path="/what-if-simulator" element={<WhatIfSimulatorPage />} />
        <Route path="/data-upload" element={<DataUploadPage />} />
        <Route path="/reports" element={<ReportsPage />} />
        <Route path="/business-profile" element={<BusinessProfilePage />} />
        <Route path="*" element={<Navigate to="/dashboard" replace />} />
      </Routes>
    </BrowserRouter>
  );
}
