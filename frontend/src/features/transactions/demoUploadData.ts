import { IngestionPreviewState } from '@/types/ingestion';

export const DEFAULT_INGESTION_PREVIEW: IngestionPreviewState = {
  category: 'transactions',
  fileName: 'dec_2026_bank_transactions.csv',
  fileSizeLabel: '1.42 MB',
  progressPercent: 100,
  schemaCheckPassed: true,
  totalRows: 1248,
  validRows: 1245,
  failedRows: 3,
  netCashImpact: 412000,
  currentStep: 3,
  committed: false,
  issues: [
    {
      row: 142,
      field: 'amount',
      reason: 'Must be a positive decimal (found "-1200").',
    },
    {
      row: 588,
      field: 'transaction_date',
      reason: 'Invalid date format (expected YYYY-MM-DD).',
    },
    {
      row: 910,
      field: 'direction',
      reason: 'Direction must be IN or OUT (found "PENDING").',
    },
  ],
};
