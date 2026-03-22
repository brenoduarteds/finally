# FinAlly E2E Tests

Playwright end-to-end tests for the FinAlly trading workstation.

## Prerequisites

- Node.js 18+
- Docker (for running the app)

## Setup

```bash
cd test
npm install
npx playwright install chromium
```

## Run

Start the app first:

```bash
docker compose -f docker-compose.test.yml up -d --build
# Wait for healthcheck to pass
```

Then run tests:

```bash
npm test
```

## Options

- `npm run test:headed` — run with visible browser
- `npm run test:ui` — Playwright UI mode
