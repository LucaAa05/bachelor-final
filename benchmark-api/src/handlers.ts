import { consumeColdStartFlag, runTimedQuery } from "./db";
import { writeLog } from "./logger";
import { BenchmarkResult, ClassifiedError, ItemRow, RequestMeta } from "./types";

function classifyError(err: unknown): ClassifiedError {

    if (err instanceof Error) {
        const pgErr = err as Error & { code?: string };
        return {
            errorName: err.name,
            errorMessage: err.message,
            errorCode: pgErr.code ?? null,
        };
    }

    return {
        errorName: "UnknownError",
        errorMessage: String(err),
        errorCode: null,
    };
}

export async function handleHealth(meta: RequestMeta): Promise<BenchmarkResult> {

    const start = performance.now();
    const cold = consumeColdStartFlag();
    const handlerMs = Number((performance.now() - start).toFixed(2));

    writeLog("info", "request_completed", {
        runId: meta.runId,
        requestId: meta.requestId,
        route: "Get /health",
        coldStart: cold.coldStart,
        processUptimeMs: cold.processUptimeMs,
        handlerMs,
        status: 200,
    });

    return {
        status: 200,
        body: {
            ok: true,
            runId: meta.runId,
            requestId: meta.requestId,
            platform: process.env.RUNTIME_TARGET || "unknown",
            coldStart: cold.coldStart,
            processUptimeMs: cold.processUptimeMs,
            handlerMs,
        },
    };
}

export async function handleGetItem(meta: RequestMeta, rawId: string): Promise<BenchmarkResult> {

    const id = Number(rawId);

    if (!Number.isInteger(id) || id <= 0) {

        writeLog("warn", "invalid_request_param", {
            runId: meta.runId,
            requestId: meta.requestId,
            route: "GET /items/:id",
            rawId,
            status: 400,
        });

        return {
            status: 400,
            body: { errpr: "Invalid id", runId: meta.runId, requestId: meta.requestId },
        };
    }

    const cold = consumeColdStartFlag();

    try {

        const queryResult = await runTimedQuery<ItemRow>("SELECT id, payload, created_at FROM items WHERE id = $1", [id]);

        if (queryResult.rowCount === 0) {
            writeLog("info", "item_not_found", {
                runId: meta.runId,
                requestId: meta.requestId,
                route: "Get /items:id",
                itemId: id,
                coldStart: cold.coldStart,
                dbConnectMs: queryResult.dbConnectMs,
                dbQueryMs: queryResult.dbQueryMs,
                status: 404,
            });

            return {
                status: 404,
                body: {
                    error: "Not found",
                    runId: meta.runId,
                    requestId: meta.requestId,
                    coldStart: cold.coldStart,
                    dbConnectMs: queryResult.dbConnectMs,
                    dbQueryMs: queryResult.dbQueryMs,
                },
            };
        }

        writeLog("info", "request_completed", {
            runId: meta.runId,
            requestId: meta.requestId,
            route: "GET /items/:id",
            itemId: id,
            coldStart: cold.coldStart,
            processUptimeMs: cold.processUptimeMs,
            dbConnectMs: queryResult.dbConnectMs,
            dbQueryMs: queryResult.dbQueryMs,
            status: 200,
        });

        return {
            status: 200,
            body: {
                item: queryResult.rows[0],
                runId: meta.runId,
                requestId: meta.requestId,
                coldStart: cold.coldStart,
                dbConnectMs: queryResult.dbConnectMs,
                dbQueryMs: queryResult.dbQueryMs,
            },
        };
    } catch (err) {

        const info = classifyError(err);
        writeLog("error", "db_operation_failed", {
            runId: meta.runId,
            requestId: meta.requestId,
            route: "GET /items/:id",
            itemId: id,
            coldStart: cold.coldStart,
            status: 503,
            ...info,
        });
        return {
            status: 503,
            body: {
                error: "Database operation failed",
                errorCode: info.errorCode,
                runId: meta.runId,
                requestId: meta.requestId,
                coldStart: cold.coldStart,
            },
        };
    }
}

export async function handleCreateItem(meta: RequestMeta, payload: unknown): Promise<BenchmarkResult> {

    const cold = consumeColdStartFlag();

    try {

        const queryResult = await runTimedQuery<ItemRow>("INSERT INTO items (payload) VALUES ($1::jsonb) RETURNING id, created_at", [JSON.stringify(payload ?? {})]);

        writeLog("info", "request_completed", {
            runId: meta.runId,
            requestId: meta.requestId,
            route: "POST /items",
            coldStart: cold.coldStart,
            processUptimeMs: cold.processUptimeMs,
            dbConnectMs: queryResult.dbConnectMs,
            dbQueryMs: queryResult.dbQueryMs,
            status: 201,
        });

        return {
            status: 201,
            body: {
                created: queryResult.rows[0],
                runId: meta.runId,
                requestid: meta.requestId,
                coldStart: cold.coldStart,
                dbConnectMs: queryResult.dbConnectMs,
                dbQueryMs: queryResult.dbQueryMs,
            },
        };

    } catch (err) {

        const info = classifyError(err);
        writeLog("error", "db_operation_failed", {
            runId: meta.runId,
            requestId: meta.requestId,
            route: "POST /items",
            coldstart: cold.coldStart,
            status: 503,
            ...info,
        });

        return {
            status: 503,
            body: {
                error: "Database operation failed",
                errorCode: info.errorCode,
                runId: meta.runId,
                requestId: meta.requestId,
                coldStart: cold.coldStart,
            },
        };
    }

}
