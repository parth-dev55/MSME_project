import { RowValidationIssue, UploadCategory } from '@/types/ingestion';
import { downloadTextFile } from '@/utils/formatters';

export const CSV_TEMPLATES: Record<
  UploadCategory,
  { filename: string; requiredHeaders: string[]; content: string }
> = {
  transactions: {
    filename: 'transactions_template.csv',
    requiredHeaders: [
      'transaction_date',
      'description',
      'amount',
      'direction',
      'category',
      'counterparty',
    ],
    content: [
      'transaction_date,description,amount,direction,category,counterparty',
      '2026-12-03,Customer payment,125000,IN,CUSTOMER_RECEIPT,ABC Traders',
      '2026-12-05,Raw material purchase,45000,OUT,RAW_MATERIAL,XYZ Supply',
      '2026-12-08,Electricity bill,8000,OUT,UTILITIES,Power Company',
    ].join('\n'),
  },
  invoices: {
    filename: 'invoices_template.csv',
    requiredHeaders: [
      'invoice_number',
      'customer_name',
      'invoice_date',
      'due_date',
      'amount',
      'paid_amount',
      'payment_date',
      'status',
    ],
    content: [
      'invoice_number,customer_name,invoice_date,due_date,amount,paid_amount,payment_date,status',
      'INV-001,ABC Traders,2026-11-01,2026-11-30,50000,50000,2026-11-20,PAID',
      'INV-002,North Stores,2026-11-10,2026-12-09,75000,0,,OVERDUE',
    ].join('\n'),
  },
  inventory: {
    filename: 'inventory_template.csv',
    requiredHeaders: ['sku', 'product_name', 'quantity', 'unit_cost', 'stock_date'],
    content: [
      'sku,product_name,quantity,unit_cost,stock_date',
      'SKU-001,Precision Bearing A,120,250,2026-12-15',
      'SKU-002,Machined Flange B,60,400,2026-12-15',
    ].join('\n'),
  },
};

export function triggerTemplateDownload(category: UploadCategory): void {
  const tpl = CSV_TEMPLATES[category];
  downloadTextFile(tpl.filename, tpl.content);
}

/**
 * Lightweight client-side preview parser for uploaded CSV files in demo mode.
 * Authoritative validation & persistence happen on the Spring Boot backend.
 */
export function parseCsvPreview(
  text: string,
  category: UploadCategory
): {
  schemaCheckPassed: boolean;
  totalRows: number;
  validRows: number;
  failedRows: number;
  netCashImpact: number;
  issues: RowValidationIssue[];
} {
  const lines = text
    .split(/\r?\n/)
    .map((line) => line.trim())
    .filter((line) => line.length > 0);

  if (lines.length === 0) {
    return {
      schemaCheckPassed: false,
      totalRows: 0,
      validRows: 0,
      failedRows: 1,
      netCashImpact: 0,
      issues: [{ row: 1, field: 'file', reason: 'Uploaded CSV file is empty.' }],
    };
  }

  const headers = lines[0].split(',').map((h) => h.trim().toLowerCase());
  const required = CSV_TEMPLATES[category].requiredHeaders;
  const missingHeaders = required.filter((req) => !headers.includes(req));

  if (missingHeaders.length > 0) {
    return {
      schemaCheckPassed: false,
      totalRows: Math.max(0, lines.length - 1),
      validRows: 0,
      failedRows: Math.max(1, lines.length - 1),
      netCashImpact: 0,
      issues: [
        {
          row: 1,
          field: 'headers',
          reason: `Missing required columns: ${missingHeaders.join(', ')}`,
        },
      ],
    };
  }

  const issues: RowValidationIssue[] = [];
  let validRows = 0;
  let netCashImpact = 0;

  const amountIdx = headers.indexOf('amount');
  const directionIdx = headers.indexOf('direction');
  const quantityIdx = headers.indexOf('quantity');
  const unitCostIdx = headers.indexOf('unit_cost');

  for (let i = 1; i < lines.length; i += 1) {
    const cols = lines[i].split(',').map((c) => c.trim());
    const rowNum = i + 1;

    if (cols.length < headers.length) {
      issues.push({
        row: rowNum,
        field: 'row',
        reason: 'Incomplete column count in CSV row.',
      });
      continue;
    }

    if (category === 'transactions') {
      const amount = Number(cols[amountIdx]);
      const dir = (cols[directionIdx] || '').toUpperCase();
      if (!Number.isFinite(amount) || amount <= 0) {
        issues.push({
          row: rowNum,
          field: 'amount',
          reason: 'Must be a positive decimal amount.',
        });
        continue;
      }
      if (dir !== 'IN' && dir !== 'OUT') {
        issues.push({
          row: rowNum,
          field: 'direction',
          reason: 'Direction must be IN or OUT.',
        });
        continue;
      }
      netCashImpact += dir === 'IN' ? amount : -amount;
    } else if (category === 'invoices') {
      const amount = Number(cols[amountIdx]);
      if (!Number.isFinite(amount) || amount <= 0) {
        issues.push({
          row: rowNum,
          field: 'amount',
          reason: 'Invoice amount must be a positive decimal.',
        });
        continue;
      }
      netCashImpact += amount;
    } else {
      const qty = Number(cols[quantityIdx]);
      const cost = Number(cols[unitCostIdx]);
      if (!Number.isFinite(qty) || qty < 0 || !Number.isFinite(cost) || cost < 0) {
        issues.push({
          row: rowNum,
          field: 'quantity/unit_cost',
          reason: 'Quantity and unit cost must be non-negative numbers.',
        });
        continue;
      }
      netCashImpact += qty * cost;
    }

    validRows += 1;
  }

  return {
    schemaCheckPassed: true,
    totalRows: Math.max(0, lines.length - 1),
    validRows,
    failedRows: issues.length,
    netCashImpact,
    issues,
  };
}
