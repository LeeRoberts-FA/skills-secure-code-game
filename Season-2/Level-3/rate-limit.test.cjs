const assert = require('node:assert/strict');
const request = require('supertest');
const server = require('./code');
(async () => {
  try {
    for (let i = 0; i < 60; i++) {
      const response = await request(server).post('/ufo').set('Content-Type', 'application/json').send({});
      assert.equal(response.status, 200);
    }
    const response = await request(server).post('/ufo').set('Content-Type', 'application/json').send({});
    assert.equal(response.status, 429);
    console.log('PASS: request rate limiter returns HTTP 429 at threshold');
  } finally {
    server.close();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
