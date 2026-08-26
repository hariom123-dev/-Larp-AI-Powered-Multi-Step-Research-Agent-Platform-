import fetch from 'node-fetch';
import { X402PaymentLayer } from '../orchestrator/x402PaymentLayer.js';

(async () => {
  const layer = new X402PaymentLayer();
  const stepId = 'synthesize';
  const stepName = 'Report Synthesis';
  const apiUrl = 'http://localhost:3000/api/research/synthesize';

  const { result, receipt } = await layer.callWithPayment(stepId, stepName, 'synthesize', async () => {
    const resp = await fetch(apiUrl, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ query: 'demo query', sessionId: 'demo1' }),
    });
    const data = await resp.json();
    return data;
  });

  console.log('--- API RESULT ---');
  console.dir(result, { depth: null });
  console.log('\n--- PAYMENT RECEIPT ---');
  console.dir(receipt, { depth: null });
})();
