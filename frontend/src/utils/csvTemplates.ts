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

export const SAMPLE_DATASET_CONTENT: Record<
  'transactions_12m' | 'transactions_edge' | 'invoices' | 'inventory',
  { filename: string; category: UploadCategory; content: string }
> = {
  transactions_12m: {
    filename: 'sample_transactions_12m.csv',
    category: 'transactions',
    content: [
      'transaction_date,description,amount,direction,category,counterparty',
      '2026-01-10,Precision shaft batch payment,285000,IN,CUSTOMER_RECEIPT,Bharat Mobility Pvt Ltd',
      '2026-01-18,Alloy bar stock & CNC tooling,195000,OUT,RAW_MATERIAL,Jindal Metal Supply',
      '2026-02-11,Gear housing dispatch settlement,305000,IN,CUSTOMER_RECEIPT,Shakti Infra Works',
      '2026-02-20,Shopfloor payroll & power,208000,OUT,PAYROLL,Internal Operations',
      '2026-03-09,OEM coupling order receipt,340000,IN,CUSTOMER_RECEIPT,Prime Auto Assembly',
      '2026-03-21,Forging blank procurement,224000,OUT,RAW_MATERIAL,Kalyani Steel Depot',
      '2026-04-12,Export flange assembly settlement,332000,IN,CUSTOMER_RECEIPT,Bharat Mobility Pvt Ltd',
      '2026-04-22,Workshop lease & utilities,219000,OUT,UTILITIES,MIDC Industrial Estate',
      '2026-05-14,Hydraulic valve manifold receipt,365000,IN,CUSTOMER_RECEIPT,Metro Fab Engineering',
      '2026-05-25,Machining consumables & payroll,238000,OUT,PAYROLL,Internal Operations',
      '2026-06-11,Q2 OEM brake bracket settlement,392000,IN,CUSTOMER_RECEIPT,Bharat Mobility Pvt Ltd',
      '2026-06-22,Raw billets & heat treatment,246000,OUT,RAW_MATERIAL,Jindal Metal Supply',
      '2026-07-08,Monsoon plant maintenance dispatch,348000,IN,CUSTOMER_RECEIPT,Shakti Infra Works',
      '2026-07-24,Payroll & preventive maintenance,231000,OUT,PAYROLL,Internal Operations',
      '2026-08-12,Precision axle hub delivery,376000,IN,CUSTOMER_RECEIPT,Prime Auto Assembly',
      '2026-08-23,Steel coil & coolant replenishment,242000,OUT,RAW_MATERIAL,Kalyani Steel Depot',
      '2026-09-10,Festive pre-build assembly receipt,408000,IN,CUSTOMER_RECEIPT,Bharat Mobility Pvt Ltd',
      '2026-09-21,Production overtime & vendor pay,259000,OUT,PAYROLL,Internal Operations',
      '2026-10-13,Q3 EV bracket supply settlement,442000,IN,CUSTOMER_RECEIPT,Bharat Mobility Pvt Ltd',
      '2026-10-24,High-grade aluminum & tooling,271000,OUT,RAW_MATERIAL,Jindal Metal Supply',
      '2026-11-11,Peak OEM shipment receipt,468000,IN,CUSTOMER_RECEIPT,Metro Fab Engineering',
      '2026-11-23,Factory wages & logistics outward,284000,OUT,PAYROLL,Internal Operations',
      '2026-12-09,Year-end Tier-1 order settlement,512000,IN,CUSTOMER_RECEIPT,Bharat Mobility Pvt Ltd',
      '2026-12-16,Raw material & utility settlement,296000,OUT,RAW_MATERIAL,Kalyani Steel Depot',
    ].join('\n'),
  },
  transactions_edge: {
    filename: 'synthetic_validation_edge_cases.csv',
    category: 'transactions',
    content: [
      'transaction_date,description,amount,direction,category,counterparty',
      '2026-12-02,Valid OEM order settlement,95000,IN,CUSTOMER_RECEIPT,Bharat Mobility Pvt Ltd',
      '2026-12-04,Invalid negative invoice amount,-4500,OUT,RAW_MATERIAL,Broken Supplier',
      '2026-12-05,Valid steel coil procurement,32000,OUT,RAW_MATERIAL,Jindal Metal Supply',
      '2026-13-45,Malformed calendar date row,18500,IN,CUSTOMER_RECEIPT,Unknown Buyer',
      '2026-12-08,Valid logistics freight payout,11200,OUT,LOGISTICS,FastTrack Cargo',
      '2026-12-09,Invalid direction flag row,14000,TRANSFER,GENERAL,Internal Wallet',
      '2026-12-11,Valid machine shop receipt,64000,IN,CUSTOMER_RECEIPT,Metro Fab Engineering',
      '2026-12-14,Valid shopfloor utility payout,7800,OUT,UTILITIES,MIDC Power',
    ].join('\n'),
  },
  invoices: {
    filename: 'sample_invoices.csv',
    category: 'invoices',
    content: [
      'invoice_number,customer_name,invoice_date,due_date,amount,paid_amount,payment_date,status',
      'INV-2026-101,Bharat Mobility Pvt Ltd,2026-09-05,2026-10-05,280000,280000,2026-10-01,PAID',
      'INV-2026-102,Shakti Infra Works,2026-10-01,2026-10-31,145000,0,,OVERDUE',
      'INV-2026-103,Bharat Mobility Pvt Ltd,2026-10-12,2026-11-11,220000,100000,2026-11-08,PARTIALLY_PAID',
      'INV-2026-104,Prime Auto Assembly,2026-10-20,2026-11-19,95000,95000,2026-11-15,PAID',
      'INV-2026-105,Metro Fab Engineering,2026-11-02,2026-12-02,135000,0,,OVERDUE',
      'INV-2026-106,Bharat Mobility Pvt Ltd,2026-11-28,2026-12-28,185000,0,,PENDING',
      'INV-2026-107,Shakti Infra Works,2026-12-04,2027-01-03,110000,0,,PENDING',
      'INV-2026-108,Kisan Agri Gears,2026-12-10,2027-01-09,68000,0,,PENDING',
    ].join('\n'),
  },
  inventory: {
    filename: 'sample_inventory.csv',
    category: 'inventory',
    content: [
      'sku,product_name,quantity,unit_cost,stock_date',
      'SKU-RM-101,EN24 Alloy Steel Bar Stock (Kg),950,210,2026-12-15',
      'SKU-RM-102,A356 Aluminum Ingot (Kg),620,265,2026-12-15',
      'SKU-WIP-201,Semi-Finished Differential Housing,180,920,2026-12-15',
      'SKU-FG-301,CNC Precision Drive Shaft,240,1150,2026-12-15',
      'SKU-FG-302,High-Torque Mounting Flange,310,680,2026-12-15',
      'SKU-PKG-401,Export VCI Packaging Crates,140,190,2026-12-15',
    ].join('\n'),
  },
};

export function createSampleCsvFile(
  variant: keyof typeof SAMPLE_DATASET_CONTENT
): { category: UploadCategory; file: File } {
  const sample = SAMPLE_DATASET_CONTENT[variant];
  return {
    category: sample.category,
    file: new File([sample.content], sample.filename, { type: 'text/csv' }),
  };
}

export function triggerTemplateDownload(category: UploadCategory): void {
  const tpl = CSV_TEMPLATES[category];
  downloadTextFile(tpl.filename, tpl.content);
}

function isValidIsoDate(raw: string): boolean {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(raw)) return false;
  const [y, m, d] = raw.split('-').map(Number);
  const dt = new Date(Date.UTC(y, m - 1, d));
  return (
    dt.getUTCFullYear() === y &&
    dt.getUTCMonth() + 1 === m &&
    dt.getUTCDate() === d
  );
}

/**
 * Lightweight client-side preview parser for uploaded CSV files.
 * Authoritative validation & persistence happen on the FastAPI backend.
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

  const dateIdx = headers.indexOf('transaction_date');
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
      const txDate = (cols[dateIdx] || '').trim();
      if (!isValidIsoDate(txDate)) {
        issues.push({
          row: rowNum,
          field: 'transaction_date',
          reason: 'Expected ISO date YYYY-MM-DD.',
        });
        continue;
      }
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
