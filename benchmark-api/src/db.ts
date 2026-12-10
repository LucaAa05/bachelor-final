import { Pool, PoolClient, QueryResultRow } from "pg";
import { ColdStartInfo, TimedQueryOutcome } from "./types";

const processStartTime = Date.now();
let isFirstInvocation = true;

const useSsl =
    process.env.DB_SSL === "true" ||
    Boolean(process.env.DB_HOST?.endsWith(".rds.amazonaws.com"));

export const pool = new Pool({
    host: process.env.DB_HOST,
    port: Number(process.env.DB_PORT || 5432),
    database: process.env.DB_NAME || "benchmark",
    user: process.env.DB_USER,
    password: process.env.DB_PASSWORD,
    max: Number(process.env.DB_POOL_MAX || 2),
    idleTimeoutMillis: 30_000,
    connectionTimeoutMillis: 5_000,
    ssl: useSsl ? { rejectUnauthorized: false } : undefined,
});

pool.on("error", (err) => {
    console.error(
        JSON.stringify({
            ts: new Date().toISOString(),
            level: "error",
            event: "pg_pool_idle_error",
            platform: process.env.RUNTIME_TARGET || "unknown",
            errorName: err.name,
            errorMessage: err.message,
        })
    );
});

export function consumeColdStartFlag(): ColdStartInfo {

    const coldStart = isFirstInvocation;
    isFirstInvocation = false;

    return {
        coldStart,
        processUptimeMs: Date.now() - processStartTime,
    };

}

export async function runTimedQuery<T extends QueryResultRow>(sql: string, params: unknown[]): Promise<TimedQueryOutcome<T>> {

    const connectStart = performance.now();
    const client: PoolClient = await pool.connect();
    const dbConnectMs = Number((performance.now() - connectStart).toFixed(2));

    try {
        const queryStart = performance.now();
        const res = await client.query<T>(sql, params);
        const dbQueryMs = Number((performance.now() - queryStart).toFixed(2));

        return {
            rows: res.rows,
            rowCount: res.rowCount,
            dbConnectMs,
            dbQueryMs,
        };
    } finally {
        client.release();
    }

}