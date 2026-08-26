// Larp-Frontend/research-lab/scratch/create_redesign_pr.js
import https from 'https';

const token = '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';
const owner = 'Ultramaroon-Decency';
const repo = 'Larp';

const data = JSON.stringify({
  title: 'style: complete premium dark AI assistant visual and layout redesign of Research Lab frontend',
  head: 'feat/visual-redesign',
  base: 'main',
  body: `## Summary
This Pull Request implements a complete **visual, layout, and interaction redesign** of the **Research Lab** web application, transforming it from a traditional box-dashboard into a premium, minimalist dark AI assistant (emulating layouts like ChatGPT, Claude, and Gemini) with **zero changes** to the underlying business logic, APIs, or database handlers.

---

## Redesign Key Areas

### 1. Persistent Dark App Shell (\`index.css\`, \`App.tsx\`)
* Replaced the light mode theme variables with a **charcoal dark palette** (\`#090D16\` base background, \`#0D1626\` cards/panels, \`#070B13\` sidebar, \`#1B2536\` borders).
* Updated border radius variables to support smooth rounded corners.

### 2. Narrow Persistent Sidebar (\`Sidebar.tsx\`)
* Compact branding header showing the custom Science logo.
* **Recent Research History**: Directly threads in the user's past research sessions, ordered chronologically, showing chat bubbles and titles with truncation. Resuming past threads is triggered seamlessly on click.
* Unified bottom placement for Library, History, Settings, and Pro triggers.

### 3. Ask-Assistant Empty State (\`NewResearchView.tsx\`)
* Transformed the card form into a distraction-free AI assistant view.
* Centered welcome title and description.
* Refitted suggested research vectors into quiet, hover-highlighted prompt chips.
* Restyled the drag-and-drop file upload zone into a minimal dashed box.

### 4. Floating Rounded Composer (\`NewResearchView.tsx\`, \`ChatResearchView.tsx\`)
* Reorganized all input controls into a single floating box pinned to the bottom center.
* High-density icon actions: file input trigger, Quick Scan/Deep Dive selector, and circular send button.

### 5. Chat-Style Output Feed (\`ChatResearchView.tsx\`)
* Rebuilt the conversation feed: user queries render in compact dark bubbles on the right, and assistant syntheses render in clear typography in the center.
* Re-themed the collapsible **Agent Pipeline** and **Receipt Logs** to merge with the dark UI.

### 6. Supporting Screens (\`SavedLibraryView.tsx\`, \`HistoryView.tsx\`, \`SettingsView.tsx\`, \`BibliographyView.tsx\`, \`AuthModal.tsx\`, \`UpgradeModal.tsx\`)
* Re-skinned all tables, bento layouts, stats panels, settings toggles, dropdown select selectors, and modal popups to follow the new premium visual language.

---

## Verification
* **Frontend build check**: \`npm run build\` successfully compiled dist targets with no errors.
* **Backend test suite**: All 30 unit and integration tests passed cleanly.`
});

const options = {
  hostname: 'api.github.com',
  port: 443,
  path: `/repos/${owner}/${repo}/pulls`,
  method: 'POST',
  headers: {
    'User-Agent': 'Antigravity-Agent',
    'Authorization': `token ${token}`,
    'Accept': 'application/vnd.github+json',
    'X-GitHub-Api-Version': '2022-11-28',
    'Content-Type': 'application/json',
    'Content-Length': data.length
  }
};

console.log('Sending pull request creation payload to GitHub...');
const req = https.request(options, (res) => {
  let body = '';
  res.on('data', (chunk) => body += chunk);
  res.on('end', () => {
    console.log(`Status: ${res.statusCode}`);
    try {
      const parsed = JSON.parse(body);
      if (res.statusCode === 201) {
        console.log('🎉 Pull Request Created Successfully!');
        console.log(`PR URL: ${parsed.html_url}`);
      } else {
        console.error('❌ Failed to create PR:', parsed.message || parsed);
        if (parsed.errors) {
          console.error('Errors:', JSON.stringify(parsed.errors, null, 2));
        }
      }
    } catch (e) {
      console.error('Could not parse response:', body);
    }
  });
});

req.on('error', (e) => {
  console.error('Request error:', e);
});

req.write(data);
req.end();
