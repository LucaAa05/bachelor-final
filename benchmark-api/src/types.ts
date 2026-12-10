export type LogLevel = "info" | "warn" | "error";

export interface LogContext {
    runId: string;
    requestId: string;
    platform?: string;
    route?: string;
    coldStart?: boolean;
    [key: string]: unknown;
}

export interface RequestMeta {
    runId: string;
    requestId: string;
}

export interface BenchmarkResult {
    status: number;
    body: Record<string, unknown>;
}

export interface ItemRow {
    id: number;
    payload: unknown;
    created_at: string;
}

export interface ColdStartInfo {
    coldStart: boolean;
    processUptimeMs: number;
}

export interface TimedQueryOutcome<T> {
    rows: T[];
    rowCount: number | null;
    dbConnectMs: number;
    dbQueryMs: number;
}

export interface ClassifiedError {
    errorName: string;
    errorMessage: string;
    errorCode: string | null;
}