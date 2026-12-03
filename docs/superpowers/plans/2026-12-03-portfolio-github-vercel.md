# Bilingual Portfolio Preview Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Publish the current bilingual portfolio preview as a one-file GitHub repository and a Vercel deployment, then share its URL.

**Architecture:** Keep the preview self-contained in one `index.html` with inline CSS and JavaScript. Store it in a new isolated local repository so unrelated files in the current workspace cannot enter the GitHub push. Create a private GitHub repository, connect that specific repository to the already-authenticated Vercel account, and deploy the static page with the three visual directions available for review.

**Tech Stack:** Static HTML, CSS, and JavaScript; Git; GitHub; Vercel; Playwright MCP for browser screenshots and deployment review.

**Spec:** `docs/superpowers/specs/2026-12-03-personal-portfolio-design.md`

## Global Constraints

- Korean is the default language; Japanese is available through a visible language switch.
- Target roles are Content Marketer and PM at Korean and Japanese game and webtoon companies.
- Use only candidate-supplied names, metrics, responsibilities, and the two supplied video URLs.
- The GitHub repository name is exactly `sesac_my_portfoli`.
- Push only the portfolio app file; do not include this workspace's other files, design documents, screenshots, or server helper.
- Use a private GitHub repository and a public Vercel preview URL unless the account flow requires a different choice.
- Keep the three visual directions available in the preview for review; the current candidate name and contact placeholders remain clearly marked until supplied.
- Use the already-authenticated Vercel CLI account; do not print or persist credentials in source files.
- Verify the preview with requested desktop/mobile screenshots and a direct visit to the deployed URL; do not add a test suite.

## Review Focus

- **Locale switch:** Korean and Japanese versions both render all labels and project copy, and the document language matches the selected locale. Check both language states in the browser.
- **Responsive layout:** At a 390px viewport, text, project cards, and controls remain visible without horizontal overflow or overlapping controls. Check the mobile screenshot.
- **Video destinations:** Gen.G Academy and MapleStory M cards use exactly the supplied YouTube URLs. Inspect both link destinations.
- **Metric integrity:** The seven-day X growth, channel-view increase, and one-month channel launch retain the supplied values and context. Compare visible copy with the design spec.
- **Deployment access:** The Vercel URL opens the static page and its links without requiring a Vercel login. Visit the resulting URL in a browser.

---

### Task 1: Prepare the single-file portfolio preview

**Files:**
- Create: `portfolio-publish/index.html`
- Source reference: `.playwright-mcp/portfolio-mockup.html`

**Interfaces:**
- Produces: a self-contained `index.html` with all styles and interactions inline; no package manager or build step.

- [ ] **Step 1: Create an isolated publishing directory** named `portfolio-publish` and initialize a new Git repository inside it, separate from the workspace root repository.
- [ ] **Step 2: Copy the current mockup into `portfolio-publish/index.html`**, retaining only the app page and omitting `mock-server.cjs`, screenshots, console logs, the design spec, and unrelated workspace files.
- [ ] **Step 3: Implement the KR/JP switch in `index.html`** so it changes all visible site copy, the document `lang` attribute, and the selected-state label; Korean remains the default.
- [ ] **Step 4: Confirm the three visual directions still switch** and that both supplied video cards retain their exact external URLs.
- [ ] **Step 5: Open the local page with Playwright MCP** and capture a desktop screenshot for each direction plus a clean 390px mobile screenshot; inspect the screenshots for overflow, overlap, and typography hierarchy.

### Task 2: Create and push the GitHub repository

**Files:**
- Repository: `sesac_my_portfoli`
- Tracked app file: `index.html`

**Interfaces:**
- Consumes: `portfolio-publish/index.html` from Task 1.
- Produces: a GitHub remote on the private repository `sesac_my_portfoli`, with only the app file in the initial commit.

- [ ] **Step 1: Create the private GitHub repository** `sesac_my_portfoli` under the authenticated GitHub account, without adding a README, license, or template files.
- [ ] **Step 2: Commit only `index.html`** in the isolated repository with commit message `feat: add bilingual portfolio preview`.
- [ ] **Step 3: Add the new GitHub remote and push the main branch.** Confirm the remote repository contains only `index.html`.

### Task 3: Connect the GitHub repository to Vercel and deploy

**Files:**
- Vercel project configuration: set in Vercel project settings; keep the one-file static app unchanged.

**Interfaces:**
- Consumes: the pushed `sesac_my_portfoli` GitHub repository and the existing Vercel CLI login.
- Produces: a Vercel project connected to that repository and its public deployment URL.

- [ ] **Step 1: Import `sesac_my_portfoli` into Vercel** using the authenticated account and grant access only to the selected repository if GitHub asks for repository scope.
- [ ] **Step 2: Configure the project as a static HTML site** with the repository root as the output; no framework build command is required.
- [ ] **Step 3: Deploy the imported repository** and record the literal Vercel URL returned by the deployment.

### Task 4: Verify and hand off the preview URL

**Files:**
- No additional application files.

**Interfaces:**
- Consumes: the live deployment URL from Task 3.
- Produces: a confirmed URL and a summary of the files pushed.

- [ ] **Step 1: Open the deployed URL** and confirm the page loads publicly.
- [ ] **Step 2: Use Playwright MCP** to inspect the Korean default, Japanese switch, all three visual directions, both video links, and the mobile layout.
- [ ] **Step 3: Report the deployed URL**, the private GitHub repository name, and the single tracked application file; identify the name/contact placeholders as remaining draft content.
