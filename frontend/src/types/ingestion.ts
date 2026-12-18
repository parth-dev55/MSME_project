export type UploadCategory = 'transactions' | 'invoices' | 'inventory';

export interface RowValidationIssue {
  row?: number;
  field: string;
  reason: string;
}

export interface IngestionPreviewState {
  category: UploadCategory;
  fileName: string;
  fileSizeLabel: string;
  progressPercent: number;
  schemaCheckPassed: boolean;
  totalRows: number;
  validRows: number;
  failedRows: number;
  netCashImpact: number;
  currentStep: 1 | 2 | 3 | 4 | 5;
  committed: boolean;
  issues: RowValidationIssue[];
}
