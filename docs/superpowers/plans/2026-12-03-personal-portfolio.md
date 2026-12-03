# Personal Portfolio Website Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a bilingual, one-page portfolio for Korean and Japanese game and digital-content employers that presents the candidate's content-marketing and Japan game-business PM work.

**Architecture:** Use a lightweight static site at the repository root so Vercel can serve it without a backend or build step. Keep Korean and Japanese copy in a small locale data module, render the shared page from that data, and use CSS for the dark Studio visual direction and responsive layouts.

**Tech Stack:** Semantic HTML, CSS, browser-native JavaScript modules, Vercel static hosting, and Playwright MCP for requested screenshot review.

**Spec:** `docs/superpowers/specs/2026-12-03-personal-portfolio-design.md`

## Global Constraints

- "Provide Korean as the default language and a Japanese-language version with a visible language switch."
- "Prepare the site for deployment on Vercel."
- "The user selected approach 1." (Single-page portfolio.)
- "The user selected the **Studio dark direction**: deep navy surfaces, high-contrast light text, and a vivid lime accent, with restrained borders and clear metric/project cards."
- "No additional metrics, causal claims, or work artifacts should be invented."
- "The candidate has approved public display of the supplied creator/company names, metrics, and video links."
- "Draft Japanese copy from the Korean content; the candidate will review it before publication."
- "Employment dates have not been supplied. Show the confirmed employer and role labels without dates until dates are provided."
- "Use Playwright MCP to capture desktop and mobile screens during design review. Inspect the screenshots for text wrapping, hierarchy, contrast, and spacing, then refine the visual design and capture the updated screens."

## File Structure

- Create `index.html` — semantic one-page structure, metadata, section anchors, and content mount points.
- Create `styles.css` — Studio dark palette, typography, cards, responsive layout, reduced-motion behavior, and focus styles.
- Create `src/content.js` — Korean and Japanese locale data, verified outcomes, employer/role labels, skill groups, and project/video links.
- Create `src/main.js` — render locale data, switch language, update document language, and expose empty contact fields without fake values.
- Modify `README.md` — local preview and Vercel static-site deployment notes without replacing the existing course documentation.
- Use `.playwright-mcp/portfolio-*.png` for review captures; keep the disposable mockup source separate from the production entry point.

## Review Focus

1. Korean and Japanese text at narrow widths can wrap awkwardly; inspect the 390 px mobile screenshot and refine line lengths and card spacing.
2. Switching language must update every visible section and the document `lang` attribute; verify Korean default and Japanese selection in Playwright MCP.
3. Metrics and attributions can be misstated; compare rendered copy against the supplied case details before screenshot approval.
4. Missing name/contact details must not leak as fabricated or placeholder public content; verify empty fields are omitted or clearly held for completion.
5. Dark palette and focus indicators must remain readable; inspect desktop/mobile captures and keyboard focus on navigation, locale switch, and video links.

---

### Task 1: Build the shared static portfolio shell

**Files:**
- Create: `index.html`
- Create: `styles.css`

**Interfaces:**
- Produces: semantic landmarks and IDs `#work`, `#about`, and `#contact`; a header locale control with ID `#language-toggle`; main content container `#portfolio-content`.

- [ ] **Step 1: Add semantic page structure** in `index.html`: header/navigation, hero, metrics, selected work, capabilities, experience, contact, and footer. Add Korean as initial document language and accessible labels for navigation and locale control.
- [ ] **Step 2: Add the Studio dark visual system** in `styles.css`: start from the reviewed mockup palette (`#111522` background, `#f4f5fa` text, `#b8ef56` accent), use high-contrast text, restrained borders, consistent spacing, and visible keyboard focus.
- [ ] **Step 3: Add responsive rules** for desktop and mobile layouts; avoid horizontal overflow and keep hero text, metric groups, and project cards readable at 390 px.
- [ ] **Step 4: Inspect the shell with Playwright MCP** at desktop and 390 px; capture `.playwright-mcp/portfolio-shell-desktop.png` and `.playwright-mcp/portfolio-shell-mobile.png`. Expected: no clipped text, nav controls remain reachable, and the dark palette has readable contrast.

### Task 2: Add verified profile and project content

**Files:**
- Create: `src/content.js`
- Create: `src/main.js`
- Modify: `index.html`

**Interfaces:**
- Produces: `portfolioContent.ko` and `portfolioContent.ja`, each containing `profile`, `metrics`, `projects`, `capabilities`, `experience`, and `contact` fields consumed by `renderPortfolio(locale)`.
- `renderPortfolio(locale: "ko" | "ja") -> void` fills `#portfolio-content` from the selected locale data.

- [ ] **Step 1: Define Korean content data** with the confirmed roles HanbitSoft — 일본 사업 PM and 행복우물출판사 — 출판 마케터; leave dates, name, email, and profile URLs empty until supplied.
- [ ] **Step 2: Add the three primary case studies**: Granado Espada M Japan launch/campaign; freelance creator video work; publishing-house channel growth. Keep the supplied metric context exact (including +11,000 X followers in 7 days, 10,000→40,000 average views, 85,000→104,000 subscribers, and 0→30,000 news-channel subscribers in one month).
- [ ] **Step 3: Add approved video links** for Gen.G Academy (`https://youtu.be/NG016MfUqno`) and the Japan-facing MapleStory M sixth-anniversary teaser (`https://youtu.be/doXaqQnl-Q4`), with accurate contribution labels and safe external-link attributes.
- [ ] **Step 4: Render and inspect project cards** in Playwright MCP. Expected: every supplied figure has its original unit and time period, project roles are clear, and missing contact details are not clickable placeholders.

### Task 3: Add Japanese locale and language switching

**Files:**
- Modify: `src/content.js`
- Modify: `src/main.js`
- Modify: `index.html`

**Interfaces:**
- `setLocale(locale: "ko" | "ja") -> void` rerenders all localized copy, updates `<html lang>`, and updates the locale control's selected state and accessible label.

- [ ] **Step 1: Draft Japanese translations** for the approved Korean profile, project descriptions, capabilities, and navigation, preserving names, numbers, units, and role scope.
- [ ] **Step 2: Implement the locale control** so Korean is the initial locale and one activation switches all page sections to Japanese; set `<html lang="ja">` for Japanese and restore `ko` when switched back.
- [ ] **Step 3: Present the Japanese draft to the candidate for review** before using it in a production deployment; incorporate corrections in `src/content.js`.
- [ ] **Step 4: Verify both locales** with Playwright MCP screenshots. Expected: no mixed-language sections, Korean is default, Japanese copy is reviewable, and the mobile layout remains readable in both scripts.

### Task 4: Refine the selected visual design from screenshots

**Files:**
- Modify: `styles.css`
- Modify: `index.html` (only if semantic or content hierarchy needs adjustment)

**Interfaces:**
- Consumes: rendered Korean/Japanese page from Tasks 1–3.
- Produces: reviewed desktop and mobile layout using the selected Studio dark direction.

- [ ] **Step 1: Capture full-page Playwright MCP screenshots** at desktop and 390 px for Korean and Japanese.
- [ ] **Step 2: Inspect hierarchy, spacing, line breaks, contrast, card balance, and keyboard focus**; refine CSS for any visible issues, especially the hero headline and Japanese text wrapping.
- [ ] **Step 3: Capture final review screenshots** as `.playwright-mcp/portfolio-final-ko-desktop.png`, `.playwright-mcp/portfolio-final-ko-mobile.png`, `.playwright-mcp/portfolio-final-ja-desktop.png`, and `.playwright-mcp/portfolio-final-ja-mobile.png`.
- [ ] **Step 4: Review the final captures with the candidate** and record any accepted final visual adjustments before deployment.

### Task 5: Prepare the repository for Vercel static hosting

**Files:**
- Modify: `README.md`

**Interfaces:**
- Consumes: root `index.html`, `styles.css`, and `src/` modules.
- Produces: documented local preview and Vercel deployment setup; no backend or environment variables.

- [ ] **Step 1: Add a concise portfolio section** to `README.md` describing the static entry point, local preview, and Vercel project root/output expectations; preserve the existing learning-project notes.
- [ ] **Step 2: Confirm deployment readiness**: root contains the static entry point, all referenced assets/modules resolve, no secrets or private files are included, and links point to the supplied public videos.
- [ ] **Step 3: Leave production deployment for after candidate content review** of Japanese copy and completion of name/contact details; the project remains Vercel-ready in the meantime.

## Plan Self-Review

- Spec coverage: audience and two target roles (Tasks 1–2); three work areas and supplied metrics/links (Task 2); Korean default and Japanese review/switch (Task 3); dark Studio visual direction and Playwright screenshot iteration (Tasks 1 and 4); responsive behavior and accessibility (Tasks 1 and 4); Vercel readiness (Task 5); missing personal/contact data handled without fabrication (Task 2).
- No automated test suite is added in this plan; the verification requested by the candidate is Playwright MCP screenshot capture and visual review.
- Production deployment is gated on the candidate's Japanese-copy review and name/contact completion.
