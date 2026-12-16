import http from 'k6/http';
import { check, sleep } from 'k6';

export const options = {
  stages: [
    { duration: '5s', target: 10 },   // up to 10 users 
    { duration: '10s', target: 10 },  // keep 10 users
    { duration: '5s', target: 0 },    // ramp down to 0 users
  ],
  thresholds: {
    http_req_duration: ['p(95)<500'], // p95 < 500ms
    http_req_failed: ['rate<0.01'],    // error rate < 1%
  },
};

export default function () {
  const payload = JSON.stringify({
    age: 30,
    coverage: 10000,
  });

  const params = {
    headers: { 'Content-Type': 'application/json' },
  };

  const res = http.post('http://127.0.0.1:5000/api/quote', payload, params);

  check(res, {
    'status is 200': (r) => r.status === 200,
    'premium is 100': (r) => r.json().premium === 100.0,
  });

  sleep(1);
}