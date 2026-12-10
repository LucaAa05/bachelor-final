import { app, HttpRequest, HttpResponseInit, InvocationContext } from "@azure/functions";
import crypto from "node:crypto";
import { handleCreateItem, handleGetItem, handleHealth } from "./handlers";
import { writeLog } from "./logger";
import { RequestMeta } from "./types";

function normalizeRoutePath(pathname: string): string {
    const withoutApiPrefix = pathname.replace(/^\/api(?=\/|$)/, "");
    return withoutApiPrefix || "/";
}

async function parseJsonBody(req: HttpRequest): Promise<unknown> {
    const text = await req.text();
    if (!text) return {};
    try {
        return JSON.parse(text);
    } catch {
        return { _rawInvalidJson: text };
    }
}

async function routeBenchmark(
    req: HttpRequest,
    context: InvocationContext
): Promise<HttpResponseInit> {
    const meta: RequestMeta = {
        runId: req.headers.get("x-benchmark-run")?.trim() || "untagged-run",
        requestId:
            req.headers.get("x-request-id")?.trim() ||
            context.invocationId ||
            crypto.randomUUID(),
    };

    const method = req.method.toUpperCase();
    const path = normalizeRoutePath(new URL(req.url).pathname);

    if (method === "GET" && path === "/health") {
        const r = await handleHealth(meta);
        return {
            status: r.status,
            headers: { "x-request-id": meta.requestId },
            jsonBody: r.body,
        };
    }

    const itemMatch = path.match(/^\/items\/([^/]+)$/);
    if (method === "GET" && itemMatch) {
        const r = await handleGetItem(meta, itemMatch[1]);
        return {
            status: r.status,
            headers: { "x-request-id": meta.requestId },
            jsonBody: r.body,
        };
    }

    if (method === "POST" && path === "/items") {
        const body = await parseJsonBody(req);
        const r = await handleCreateItem(meta, body);
        return {
            status: r.status,
            headers: { "x-request-id": meta.requestId },
            jsonBody: r.body,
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
        status: 404,
        headers: { "x-request-id": meta.requestId },
        jsonBody: { error: "Not found", runId: meta.runId, requestId: meta.requestId },
    };
}

app.http("benchmark", {
    methods: ["GET", "POST"],
    authLevel: "anonymous",
    route: "{*segments}",
    handler: routeBenchmark,
});

