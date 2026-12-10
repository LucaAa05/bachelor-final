// Datei für die CaaS-Lösung(en)

import express, { Request } from "express";
import crypto from "node:crypto";
import { handleCreateItem, handleGetItem, handleHealth } from "./handlers";
import { writeLog } from "./logger";
import { RequestMeta } from "./types";

function extractMeta(req: Request, fallbackId: string): RequestMeta {
    const headerRunId = req.header("x-benchmark-run");
    const headerReqId = req.header("x-request-id");

    return {
        runId: headerRunId && headerRunId.trim() ? headerRunId.trim() : "untagged-run",
        requestId: headerReqId && headerReqId.trim() ? headerReqId.trim() : fallbackId,
    };
}

const app = express();
app.use(express.json({ limit: "1mb" }));

app.get("/health", async (req, res) => {
    const meta = extractMeta(req, crypto.randomUUID());
    const result = await handleHealth(meta);
    res.setHeader("x-request-id", meta.requestId);
    res.status(result.status).json(result.body);
});

app.get("/items/:id", async (req, res) => {
    const meta = extractMeta(req, crypto.randomUUID());
    const result = await handleGetItem(meta, req.params.id);
    res.setHeader("x-request-id", meta.requestId);
    res.status(result.status).json(result.body);
});

app.post("/items", async (req, res) => {
    const meta = extractMeta(req, crypto.randomUUID());
    const result = await handleCreateItem(meta, req.body);
    res.setHeader("x-request-id", meta.requestId);
    res.status(result.status).json(result.body);
});

app.use((req, res) => {
    const meta = extractMeta(req, crypto.randomUUID());
    writeLog("warn", "route_not_found", {
        runId: meta.runId,
        requestId: meta.requestId,
        method: req.method.toUpperCase(),
        path: req.path,
        status: 404,
    });
    res.setHeader("x-request-id", meta.requestId);
    res.status(404).json({
        error: "Not found",
        runId: meta.runId,
        requestId: meta.requestId,
    });
});

const port = Number(process.env.PORT || 8080);

app.listen(port, () => {
    writeLog("info", "server_started", {
        runId: "system",
        requestId: "startup",
        port,
    });
});