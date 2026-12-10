//Logger

import { LogContext, LogLevel } from "./types";


export function writeLog(level: LogLevel, event: string, ctx: LogContext): void {
    const entry = {
        ts: new Date().toISOString(),
        level,
        event,
        platform: ctx.platform ?? process.env.RUNTIME_TARGET ?? "unknown",
        ...ctx,
    };

    const line = JSON.stringify(entry);

    if (level === "error") {
        console.error(line);
    } else if (level === "warn") {
        console.warn(line)
    } else {
        console.log(line);
    }
}