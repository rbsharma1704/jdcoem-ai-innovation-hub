// Starter gentle local load script for SWE-QA-601 & SWE-FS-701
import http from 'k6/http';
import { check, sleep } from 'k6';

export const options = {
  vus: 5,
  duration: '10s',
  thresholds: {
    http_req_duration: ['p(95)<300'],
    http_req_failed: ['rate<0.01'],
  },
};

export default function () {
  const res = http.get('http://127.0.0.1:8001/health');
  check(res, { 'status was 200': (r) => r.status === 200 });
  sleep(1);
}
