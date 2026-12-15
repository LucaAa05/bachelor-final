import { check, sleep } from 'k6';
import http from 'k6/http';

const BASE_URL = __ENV.BASE_URL;
const API_PREFIX = (__ENV.API_PREFIX || '').replace(/\/+$/, '');
const FUNCTION_KEY = __ENV.FUNCTION_KEY || '';
const RUN_ID = __ENV.RUN_ID || `ramp-${Date.now()}`;
const READ_RATIO = parseFloat(__ENV.READ_RATIO || '0.8');
const SLEEP_SEC = parseFloat(__ENV.SLEEP_SEC || '0.05');

export const options = {
    scenarios: {
        ramp_up_load: {
            executor: 'ramping-vus',
            startVUs: 0,
            stages: [
                { duration: '1m', target: 100 },
                { duration: '1m', target: 300 },
                { duration: '1m30s', target: 600 },
                { duration: '1m30s', target: 1000 },
                { duration: '1m', target: 1000 },
                { duration: '30s', target: 0 },
            ],
            gracefulRampDown: '20s',
        },
    },
    thresholds: {
        http_req_failed: ['rate<0.05'],
        http_req_duration: ['p(50)<500', 'p(95)<2000', 'p(99)<5000'],
    },
};

export function setup() {
    if (!BASE_URL) throw new Error('Bitte BASE_URL über -e BASE_URL=... angeben.');
    console.log('CSV_HEADER;timestamp_iso;run_id;scenario;vu;iter;method;path;status;duration_ms;waiting_ms;ok');
    return { runId: RUN_ID };
}

function buildRoute(rawPath) {
    const cleanPath = rawPath.startsWith('/') ? rawPath : `/${rawPath}`;
    return `${API_PREFIX}${cleanPath}`;
}

function buildUrl(fullPath) {
    const base = BASE_URL.replace(/\/+$/, '');
    if (!FUNCTION_KEY) return `${base}${fullPath}`;
    const sep = fullPath.includes('?') ? '&' : '?';
    return `${base}${fullPath}${sep}code=${encodeURIComponent(FUNCTION_KEY)}`;
}

export default function (data) {
    const isRead = Math.random() < READ_RATIO;
    const headers = {
        'X-Run-Id': data.runId,
        'x-benchmark-run': data.runId,
        'Content-Type': 'application/json',
    };

    let res;
    let method;
    let fullPath;

    if (isRead) {
        method = 'GET';
        fullPath = buildRoute('/items/1');
        res = http.get(buildUrl(fullPath), {
            headers,
            tags: { scenario: 'ramp', method: 'GET', endpoint: 'items_id', runId: data.runId },
        });
    } else {
        method = 'POST';
        fullPath = buildRoute('/items');
        const body = JSON.stringify({
            name: `bench-${data.runId}-${__VU}-${__ITER}`,
            category: 'benchmark',
            seedIndex: __ITER + 1,
        });
        res = http.post(buildUrl(fullPath), body, {
            headers,
            tags: { scenario: 'ramp', method: 'POST', endpoint: 'items', runId: data.runId },
        });
    }

    const ok = check(res, {
        'status is 2xx': (r) => r.status >= 200 && r.status < 300,
        'is not 5xx': (r) => r.status < 500,
    });

    console.log(
        `CSV_ROW;${new Date().toISOString()};${data.runId};ramp;${__VU};${__ITER};${method};${fullPath};${res.status};${res.timings.duration.toFixed(2)};${res.timings.waiting.toFixed(2)};${ok ? 1 : 0}`
    );

    if (SLEEP_SEC > 0) sleep(SLEEP_SEC);
}