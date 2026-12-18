import { ChangeEvent, DragEvent, useRef, useState } from 'react';
import { useQueryClient } from '@tanstack/react-query';
import {
  ArrowLeft,
  Check,
  CloudUpload,
  Download,
  FileText,
  FolderOpen,
} from 'lucide-react';
import { Link } from 'react-router-dom';
import { AppLayout } from '@/components/layout/AppLayout';
import { useDemoWorkspace } from '@/context/DemoWorkspaceContext';
import { DEFAULT_INGESTION_PREVIEW } from '@/features/transactions/demoUploadData';
import { uploadCsvFile } from '@/services/endpoints/msmeApi';
import { IngestionPreviewState, UploadCategory } from '@/types/ingestion';
import {
  createSampleCsvFile,
  parseCsvPreview,
  triggerTemplateDownload,
} from '@/utils/csvTemplates';
import { formatInr, formatNumberIN } from '@/utils/formatters';

const CATEGORY_TABS: { id: UploadCategory; label: string }[] = [
  { id: 'transactions', label: 'Transaction Data' },
  { id: 'invoices', label: 'Invoices' },
  { id: 'inventory', label: 'Inventory' },
];

const PIPELINE_STEPS: { step: 1 | 2 | 3 | 4 | 5; label: string }[] = [
  { step: 1, label: '1. Upload' },
  { step: 2, label: '2. Validate' },
  { step: 3, label: '3. Process' },
  { step: 4, label: '4. Analyze' },
  { step: 5, label: '5. Dashboard Updated' },
];

export function DataUploadPage() {
  const { selectedBusiness, apiConnected } = useDemoWorkspace();
  const queryClient = useQueryClient();
  const fileInputRef = useRef<HTMLInputElement | null>(null);

  const [preview, setPreview] = useState<IngestionPreviewState>(
    DEFAULT_INGESTION_PREVIEW
  );
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [isDragging, setIsDragging] = useState(false);
  const [showIssues, setShowIssues] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [statusMessage, setStatusMessage] = useState<string | null>(null);

  const activeTabLabel =
    CATEGORY_TABS.find((t) => t.id === preview.category)?.label ??
    'Transaction Data';

  const handleCategoryChange = (category: UploadCategory) => {
    setPreview((prev) => ({
      ...prev,
      category,
      committed: false,
      currentStep: 3,
    }));
    setSelectedFile(null);
    setStatusMessage(null);
  };

  const handleFileForCategory = async (file: File, targetCategory: UploadCategory) => {
    setSelectedFile(file);
    setStatusMessage(null);
    const text = await file.text();
    const result = parseCsvPreview(text, targetCategory);
    const sizeLabel =
      file.size >= 1024 * 1024
        ? `${(file.size / (1024 * 1024)).toFixed(2)} MB`
        : `${Math.max(1, Math.round(file.size / 1024))} KB`;

    setPreview({
      category: targetCategory,
      fileName: file.name,
      fileSizeLabel: sizeLabel,
      progressPercent: 100,
      schemaCheckPassed: result.schemaCheckPassed,
      totalRows: result.totalRows,
      validRows: result.validRows,
      failedRows: result.failedRows,
      netCashImpact: result.netCashImpact,
      currentStep: 3,
      committed: false,
      issues: result.issues,
    });
    setShowIssues(result.failedRows > 0);
  };

  const handleFile = async (file: File) => {
    await handleFileForCategory(file, preview.category);
  };

  const handleLoadSample = async (
    variant: 'transactions_12m' | 'transactions_edge' | 'invoices' | 'inventory'
  ) => {
    const sample = createSampleCsvFile(variant);
    await handleFileForCategory(sample.file, sample.category);
    setStatusMessage(
      `Loaded ${sample.file.name} into validator preview. Review rows and click Commit to persist to FastAPI.`
    );
  };

  const handleFileInput = (e: ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      void handleFile(file);
    }
    e.target.value = '';
  };

  const handleDrop = (e: DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    setIsDragging(false);
    const file = e.dataTransfer.files?.[0];
    if (file) {
      void handleFile(file);
    }
  };

  const handleCommit = async () => {
    if (apiConnected && selectedFile) {
      setUploading(true);
      setStatusMessage(null);
      try {
        const res = await uploadCsvFile(
          selectedBusiness.id,
          preview.category,
          selectedFile
        );
        setPreview((prev) => ({
          ...prev,
          totalRows: res.totalRows,
          validRows: res.validRows,
          failedRows: res.errorRows,
          netCashImpact: Number(res.netValueImpact),
          issues: res.errors,
          committed: true,
          currentStep: 5,
        }));
        setStatusMessage(
          `Persisted ${res.validRows} rows to backend (${res.status}). All dashboards updated.`
        );
        await queryClient.invalidateQueries();
      } catch (err: unknown) {
        const apiDetail =
          (err as { response?: { data?: { message?: string; details?: { row?: number; field: string; reason: string }[] } } })
            ?.response?.data;
        if (apiDetail?.details) {
          setPreview((prev) => ({
            ...prev,
            schemaCheckPassed: false,
            issues: apiDetail.details ?? prev.issues,
            failedRows: apiDetail.details?.length ?? prev.failedRows,
          }));
          setShowIssues(true);
        }
        setStatusMessage(apiDetail?.message ?? 'Upload failed validation.');
      } finally {
        setUploading(false);
      }
      return;
    }

    setPreview((prev) => ({
      ...prev,
      committed: true,
      currentStep: 5,
    }));
    setStatusMessage(
      selectedFile
        ? `Preview marked ${formatNumberIN(preview.validRows)} rows ready.`
        : 'Select a real CSV file above to persist new records to FastAPI.'
    );
  };

  const impactLabel =
    preview.category === 'transactions'
      ? 'Net Cash Impact'
      : preview.category === 'invoices'
        ? 'Invoice Value'
        : 'Inventory Value';

  return (
    <AppLayout sectionLabel="Management" pageLabel="Data Uploads">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900">
            Financial Data Ingestion
          </h1>
          <p className="mt-1 text-sm text-slate-500">
            Upload transaction ledgers, GST invoices, or inventory sheets to
            refresh your financial intelligence.
          </p>
        </div>

        <Link
          to="/dashboard"
          className="inline-flex items-center gap-2 self-start rounded-lg border border-slate-200 bg-white px-4 py-2.5 text-sm font-medium text-slate-700 shadow-sm transition hover:bg-slate-50"
        >
          <ArrowLeft className="h-4 w-4" />
          Back to Overview
        </Link>
      </div>

      {/* 5-Step Progress Bar */}
      <section className="mt-6 rounded-xl border border-slate-200 bg-white px-5 py-4 shadow-sm">
        <div className="flex flex-wrap items-center justify-between gap-4">
          {PIPELINE_STEPS.map((item) => {
            const isDone =
              preview.currentStep > item.step ||
              (item.step === 5 && preview.committed);
            const isCurrent =
              preview.currentStep === item.step && !preview.committed;

            return (
              <div key={item.step} className="flex items-center gap-2.5">
                <span
                  className={[
                    'flex h-7 w-7 items-center justify-center rounded-full text-xs font-semibold',
                    isDone
                      ? 'bg-emerald-700 text-white'
                      : isCurrent
                        ? 'bg-blue-600 text-white'
                        : 'bg-slate-100 text-slate-500',
                  ].join(' ')}
                >
                  {isDone ? <Check className="h-4 w-4" /> : item.step}
                </span>
                <span
                  className={[
                    'text-sm',
                    isDone
                      ? 'font-semibold text-slate-900'
                      : isCurrent
                        ? 'font-semibold text-blue-600'
                        : 'font-medium text-slate-500',
                  ].join(' ')}
                >
                  {item.label}
                </span>
              </div>
            );
          })}
        </div>
      </section>

      <div className="mt-6 grid grid-cols-1 gap-6 lg:grid-cols-12">
        <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm lg:col-span-7">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div className="inline-flex rounded-lg border border-slate-200 bg-slate-50 p-1">
              {CATEGORY_TABS.map((tab) => {
                const active = preview.category === tab.id;
                return (
                  <button
                    key={tab.id}
                    type="button"
                    onClick={() => handleCategoryChange(tab.id)}
                    className={[
                      'rounded-md px-3.5 py-1.5 text-xs font-medium transition',
                      active
                        ? 'bg-white text-slate-900 shadow-sm'
                        : 'text-slate-600 hover:text-slate-900',
                    ].join(' ')}
                  >
                    {tab.label}
                  </button>
                );
              })}
            </div>

            <span className="text-xs font-medium text-slate-400">
              CSV (Max 25 MB)
            </span>
          </div>

          <div
            onDragOver={(e) => {
              e.preventDefault();
              setIsDragging(true);
            }}
            onDragLeave={() => setIsDragging(false)}
            onDrop={handleDrop}
            className={[
              'mt-5 flex flex-col items-center justify-center rounded-xl border-2 border-dashed px-6 py-12 text-center transition',
              isDragging
                ? 'border-blue-500 bg-blue-50/40'
                : 'border-slate-200 bg-slate-50/40',
            ].join(' ')}
          >
            <div className="flex h-12 w-12 items-center justify-center rounded-full bg-blue-50 text-blue-600">
              <CloudUpload className="h-6 w-6" />
            </div>

            <h2 className="mt-4 text-base font-semibold text-slate-900">
              Drag and drop your {activeTabLabel} file
            </h2>
            <p className="mt-1 text-xs text-slate-500">
              or browse from your computer to validate schema and import records
            </p>

            <input
              ref={fileInputRef}
              type="file"
              accept=".csv"
              onChange={handleFileInput}
              className="hidden"
            />

            <button
              type="button"
              onClick={() => fileInputRef.current?.click()}
              className="mt-5 inline-flex items-center gap-2 rounded-lg bg-blue-600 px-5 py-2.5 text-sm font-medium text-white shadow-sm transition hover:bg-blue-700"
            >
              <FolderOpen className="h-4 w-4" />
              Select CSV File
            </button>
          </div>

          <div className="mt-5 flex flex-wrap items-center gap-x-4 gap-y-2 text-xs text-slate-500">
            <span>Need a formatted starting sheet?</span>
            <button
              type="button"
              onClick={() => triggerTemplateDownload('transactions')}
              className="inline-flex items-center gap-1 font-medium text-blue-600 hover:underline"
            >
              <Download className="h-3.5 w-3.5" />
              Transactions Template
            </button>
            <button
              type="button"
              onClick={() => triggerTemplateDownload('invoices')}
              className="inline-flex items-center gap-1 font-medium text-blue-600 hover:underline"
            >
              <Download className="h-3.5 w-3.5" />
              Invoice Template
            </button>
            <button
              type="button"
              onClick={() => triggerTemplateDownload('inventory')}
              className="inline-flex items-center gap-1 font-medium text-blue-600 hover:underline"
            >
              <Download className="h-3.5 w-3.5" />
              Inventory Template
            </button>
          </div>

          <div className="mt-4 rounded-xl border border-slate-200/80 bg-slate-50/70 p-3.5">
            <div className="text-xs font-semibold text-slate-700">
              Prototype Test Datasets (One-Click Load into Validator)
            </div>
            <div className="mt-2 flex flex-wrap gap-2">
              <button
                type="button"
                onClick={() => void handleLoadSample('transactions_12m')}
                className="rounded-lg border border-blue-200 bg-white px-3 py-1.5 text-xs font-medium text-blue-700 hover:bg-blue-50"
              >
                Load 12M Sample Transactions (24 rows)
              </button>
              <button
                type="button"
                onClick={() => void handleLoadSample('transactions_edge')}
                className="rounded-lg border border-amber-200 bg-white px-3 py-1.5 text-xs font-medium text-amber-800 hover:bg-amber-50"
              >
                Load Validation Edge-Cases (3 error rows)
              </button>
              <button
                type="button"
                onClick={() => void handleLoadSample('invoices')}
                className="rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-100"
              >
                Load Sample Invoices (8 rows)
              </button>
              <button
                type="button"
                onClick={() => void handleLoadSample('inventory')}
                className="rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-100"
              >
                Load Sample Inventory (6 SKUs)
              </button>
            </div>
          </div>
        </section>

        <section className="flex flex-col justify-between rounded-xl border border-slate-200 bg-white p-6 shadow-sm lg:col-span-5">
          <div>
            <div className="flex items-center justify-between gap-2">
              <h2 className="text-lg font-semibold text-slate-900">
                Validation &amp; Progress
              </h2>
              {preview.committed ? (
                <span className="rounded-full bg-emerald-100 px-3 py-1 text-xs font-semibold text-emerald-700">
                  Committed
                </span>
              ) : preview.failedRows > 0 ? (
                <span className="rounded-full bg-amber-100 px-3 py-1 text-xs font-semibold text-amber-800">
                  {preview.failedRows} Rows Need Review
                </span>
              ) : (
                <span className="rounded-full bg-emerald-100 px-3 py-1 text-xs font-semibold text-emerald-700">
                  Ready to Commit
                </span>
              )}
            </div>

            <div className="mt-5 rounded-xl border border-slate-200/80 bg-slate-50/70 p-4">
              <div className="flex items-center justify-between gap-2 text-xs">
                <span className="flex items-center gap-2 font-semibold text-slate-800">
                  <FileText className="h-4 w-4 text-blue-600" />
                  <span className="truncate">{preview.fileName}</span>
                </span>
                <span className="font-semibold text-emerald-700">
                  {preview.progressPercent}%
                </span>
              </div>

              <div className="mt-3 h-2 w-full overflow-hidden rounded-full bg-slate-200">
                <div
                  className="h-full rounded-full bg-blue-600 transition-all"
                  style={{ width: `${preview.progressPercent}%` }}
                />
              </div>

              <div className="mt-2.5 flex items-center justify-between text-[11px] text-slate-500">
                <span>
                  Schema check:{' '}
                  <strong className="font-medium text-slate-700">
                    {preview.schemaCheckPassed ? 'Passed' : 'Failed'}
                  </strong>
                </span>
                <span>
                  {preview.fileSizeLabel} &middot;{' '}
                  {formatNumberIN(preview.totalRows)} rows
                </span>
              </div>
            </div>

            <div className="mt-4 grid grid-cols-2 gap-3">
              <div className="rounded-xl border border-slate-200 bg-white p-3.5">
                <div className="text-xs text-slate-500">Total Rows Parsed</div>
                <div className="mt-1 text-xl font-bold text-slate-900">
                  {formatNumberIN(preview.totalRows)}
                </div>
              </div>

              <div className="rounded-xl border border-slate-200 bg-white p-3.5">
                <div className="text-xs text-slate-500">Valid Records</div>
                <div className="mt-1 text-xl font-bold text-emerald-600">
                  {formatNumberIN(preview.validRows)}
                </div>
              </div>

              <button
                type="button"
                onClick={() => setShowIssues((prev) => !prev)}
                className="rounded-xl border border-slate-200 bg-white p-3.5 text-left transition hover:border-slate-300"
              >
                <div className="flex items-center justify-between text-xs text-slate-500">
                  <span>Failed / Flagged</span>
                  {preview.issues.length > 0 && (
                    <span className="text-[11px] font-medium text-blue-600">
                      {showIssues ? 'Hide' : 'Details'}
                    </span>
                  )}
                </div>
                <div className="mt-1 text-xl font-bold text-rose-600">
                  {formatNumberIN(preview.failedRows)}
                </div>
              </button>

              <div className="rounded-xl border border-slate-200 bg-white p-3.5">
                <div className="text-xs text-slate-500">{impactLabel}</div>
                <div className="mt-1 text-xl font-bold text-blue-600">
                  {formatInr(preview.netCashImpact, true)}
                </div>
              </div>
            </div>

            {showIssues && preview.issues.length > 0 && (
              <div className="mt-4 rounded-xl border border-rose-200 bg-rose-50/60 p-3 text-xs">
                <div className="font-semibold text-rose-800">
                  Row Validation Details
                </div>
                <ul className="mt-1.5 space-y-1 text-rose-700">
                  {preview.issues.map((issue, idx) => (
                    <li key={`${issue.row ?? idx}-${issue.field}`}>
                      Row {issue.row ?? '—'} (<code>{issue.field}</code>):{' '}
                      {issue.reason}
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>

          <div className="mt-5">
            {statusMessage && (
              <div className="mb-3 rounded-lg border border-emerald-200 bg-emerald-50 px-3 py-2 text-xs font-medium text-emerald-800">
                {statusMessage}
              </div>
            )}
            <button
              type="button"
              disabled={uploading || preview.validRows === 0}
              onClick={() => void handleCommit()}
              className="w-full rounded-lg bg-blue-600 px-4 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-blue-700 disabled:cursor-not-allowed disabled:bg-slate-300"
            >
              {uploading
                ? 'Persisting to Database...'
                : `Commit ${formatNumberIN(preview.validRows)} Valid Rows`}
            </button>
          </div>
        </section>
      </div>
    </AppLayout>
  );
}
