import crypto from "node:crypto";
import { handleCreateItem, handleGetItem, handleHealth } from "./handlers";
import { writeLog } from "./logger";
import { RequestMeta } from "./types";

interface LambdaEvent {
    rawPath?: string;
    path?: string;
    httpMethod?: string;
    requestContext?: {
        http?: { method?: string };
        requestId?: string;
    };
    pathParameters?: Record<string, string | undefined>;
    body?: string | null;
    isBase64Encoded?: boolean;
    headers?: Record<string, string | undefined>;
}

function normalizeHeaders(headers?: Record<string, string | undefined>): Record<string, string> {
    const out: Record<string, string> = {};

    if (!headers) return out;

    for (const [k, v] of Object.entries(headers)) {
        if (typeof v === "string") out[k.toLowerCase()] = v;
    }

    return out;
}

function parseBody(event: LambdaEvent): unknown {
    if (!event.body) return {};

    const raw = event.isBase64Encoded
        ? Buffer.from(event.body, "base64").toString("utf8")
        : event.body;

    try {
        return JSON.parse(raw);
    } catch {
        return { _rawInvalidJson: raw };
    }
}

export const handler = async (event: LambdaEvent) => {
    const headers = normalizeHeaders(event.headers);
    const method = (
        event.requestContext?.http?.method ||
        event.httpMethod ||
        "GET"
    ).toUpperCase();
    const rawPath = event.rawPath || event.path || "/";
    const path = rawPath.replace(/^\/(dev|stage|prod)(?=\/|$)/, "") || "/";

    const meta: RequestMeta = {
        runId: headers["x-benchmark-run"]?.trim() || "untagged-run",
        requestId:
            headers["x-request-id"]?.trim() ||
            event.requestContext?.requestId ||
            crypto.randomUUID(),
    };

    if (method === "GET" && path === "/health") {
        const r = await handleHealth(meta);
        return {
            statusCode: r.status,
            headers: { "content-type": "application/json", "x-request-id": meta.requestId },
            body: JSON.stringify(r.body),
        };
    }

    const itemMatch = path.match(/^\/items\/([^/]+)$/);
    if (method === "GET" && itemMatch) {
        const id = decodeURIComponent(itemMatch[1]);
        const r = await handleGetItem(meta, id);
        return {
            statusCode: r.status,
            headers: { "content-type": "application/json", "x-request-id": meta.requestId },
            body: JSON.stringify(r.body),
        };
    }

    if (method === "POST" && path === "/items") {
        const r = await handleCreateItem(meta, parseBody(event));
        return {
            statusCode: r.status,
            headers: { "content-type": "application/json", "x-request-id": meta.requestId },
            body: JSON.stringify(r.body),
        };
    }

    writeLog("warn", "route_not_found", {
        runId: meta.runId,
        requestId: meta.requestId,
        method,
        path,
        status: 404,
    });

    return {
        statusCode: 404,
        headers: { "content-type": "application/json", "x-request-id": meta.requestId },
        body: JSON.stringify({ error: "Not found", runId: meta.runId, requestId: meta.requestId }),
    };
};