export interface ValidationDetail {
  row?: number;
  field: string;
  reason: string;
}

export interface ApiErrorResponse {
  timestamp: string;
  status: number;
  code: string;
  message: string;
  path?: string;
  details?: ValidationDetail[];
}
