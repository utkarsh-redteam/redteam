# play

End-to-end browser testing project using [Playwright](https://playwright.dev/) and TypeScript.

## Contents

- `playwright.config.ts` — Playwright configuration (Chromium project, HTML reporter, trace on first retry).
- `tests/home.spec.ts` — UI test for `https://aiquality.in` verifying page title and navigation links.
- `docs/` — Reference notes on JavaScript vs. TypeScript syntax and programming constructs for QA.

## Setup & Usage

```bash
npm install
npx playwright test
```
