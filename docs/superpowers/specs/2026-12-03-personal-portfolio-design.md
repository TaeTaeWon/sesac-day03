# Personal Portfolio Website Design

## Intent

Create a bilingual personal introduction and portfolio website for hiring teams at Korean and Japanese game and webtoon companies. The portfolio should show the candidate's combined strengths in content marketing and Japanese game business project management through concrete work, responsibilities, and outcomes.

## Goals

- Let a recruiter understand the candidate's focus and strongest outcomes quickly.
- Present content marketing and PM work as two connected strengths on one portfolio site.
- Provide Korean as the default language and a Japanese-language version with a visible language switch.
- Show selected projects with the candidate's role, approach, outputs, and measurable results.
- Make video examples and contact links easy to reach.
- Prepare the site for deployment on Vercel.

## Non-goals

- A CMS, user accounts, database, or server-side application.
- Separate websites for each job title or country.
- Claiming performance metrics beyond the figures supplied by the candidate.
- Automatically translating copy at runtime.

## Audience and success

The primary audience is hiring managers and recruiters at Korean and Japanese companies in digital content, games, and webtoons. Success means they can quickly identify whether the candidate fits a content marketer or PM role, review credible examples for that role, and find a way to make contact.

## Content supplied

### Positioning

- Target roles: Content Marketer and PM.
- Experience: freelance video editor/content planner, publishing-house content planning and digital marketing, and Japan game-business PM.
- Confirmed employers and public-facing roles: HanbitSoft — Japan Business PM; Happiness Well Publishing House — Publishing Marketer.
- Market/language context: Korea and Japan; Korean is the default, Japanese is also supported.

### Case studies

1. **Granado Espada M Japan launch and operations**
   - Joined from the pre-launch stage and continued through post-launch.
   - Japan business planning and operations, local partner coordination, and project management.
   - For a Rakusta marketing campaign with Japanese company Cubic, planned and produced X campaign content and winner/non-winner banners; coordinated with Cubic and managed campaign operations; interpreted Korean-Japanese meetings; prepared contracts in both languages and handled contract procedures.
   - The Japanese account grew from 6,000 to 17,000 followers over seven days.

2. **Freelance creator and game-content production**
   - Planned and edited long-form content for creators including League of Legends pro player Lee Hojin, Jjamtasua, Kkikki, Yureu, and a horror-story creator.
   - Used Photoshop, Premiere Pro, and After Effects; adapted branding and editing style to each channel; used watch-time and trend analysis to improve content structure.
   - Supplied outcomes: a video with over 400,000 views; average channel views from 10,000 to 40,000; Kkikki's channel from 85,000 to 104,000 subscribers, contributing to the Silver Play Button milestone.
   - Produced a Gen.G Academy promotional video and participated in the first draft of a Japan-facing MapleStory M sixth-anniversary teaser. Links supplied by the candidate: https://youtu.be/NG016MfUqno and https://youtu.be/doXaqQnl-Q4.

3. **Happiness Well Publishing House content marketing**
   - Planned and operated YouTube channels, the publisher's blog, and social content; handled concepts, editing direction, thumbnails, branding, SEO, influencer outreach, and campaign support.
   - Meditation/spirituality channel: subscribers from 3,000 to 9,000 in three months; average Shorts views from 500 to 4,000; average long-form views from 30 to 3,000; top video at 13,000 views.
   - Current affairs/economics channel: launched and operated from zero, reaching 30,000 subscribers in one month.

The candidate has approved public display of the supplied creator/company names, metrics, and video links. No additional metrics, causal claims, or work artifacts should be invented. Use supplied video links and text-led project cards unless the candidate supplies approved image assets.

## Proposed page structure

1. **Hero:** candidate name/title fields (to be supplied), concise positioning, links to selected work and contact.
2. **Impact snapshot:** a small set of verified metrics, with units and context.
3. **Selected work:** three primary case studies above, distinguished by role and market; optional project links for Gen.G Academy and MapleStory M.
4. **Capabilities:** content planning/production, audience growth and analytics, Japan game-business planning/operations, partner coordination, and Korean-Japanese communication/contract workflow.
5. **Experience and tools:** concise employer/role highlights and tools (Photoshop, Premiere Pro, After Effects); omit dates until supplied.
6. **Contact:** email and/or professional profile links, to be supplied.

Use a visible Korean/Japanese switch. Draft Japanese copy from the Korean content; the candidate will review it before publication. Preserve Korean project names, metrics, and role scope. The page must work on mobile and desktop and keep project links and key outcomes keyboard accessible.

## Approaches considered

1. **Single-page portfolio (selected):** one coherent story with clear content-marketing and PM labels and case-study anchors. This supports quick recruiter scanning and connects the candidate's complementary experience.
2. **Long-form case-study site:** each project gets a dedicated detail page. It allows more process detail but needs substantially more approved content and maintenance.
3. **Role-selection portal:** visitors choose Content Marketer or PM first. It gives tailored paths but splits the story and duplicates navigation/content.

The user selected approach 1. Three visual directions were prototyped and reviewed with Playwright screenshots. The user selected the **Studio dark direction**: deep navy surfaces, high-contrast light text, and a vivid lime accent, with restrained borders and clear metric/project cards. Keep the selected one-page information architecture.

Use Playwright MCP to capture desktop and mobile screens during design review. Inspect the screenshots for text wrapping, hierarchy, contrast, and spacing, then refine the visual design and capture the updated screens. The initial screenshot review led to a clearer role-focused headline, direct video project cards, and a shorter mobile headline to prevent awkward wrapping.

## Constraints

- No existing portfolio site or application scaffold is present in the repository.
- Vercel is the intended deployment platform.
- Keep the implementation simple and suitable for a static portfolio unless new requirements call for more.
- Avoid using third-party creator/game artwork without assets the candidate is authorized to publish.
- Selected visual direction is dark Studio: deep navy, light text, vivid lime accent.
- Include a Playwright screenshot review pass for desktop and mobile and make visual refinements from the captures.
- Candidate name, portrait preference, final bio wording, email, and social/profile URLs have not yet been supplied; treat these as content placeholders, not fabricated values.
- Employment dates have not been supplied. Show the confirmed employer and role labels without dates until dates are provided.

## Builder decisions

- Select a lightweight implementation compatible with Vercel and the repository's current state.
- Choose URL and locale-switch behavior that supports direct access to Korean and Japanese copy.
- Choose responsive layout, accessible color contrast, and typography for both Korean and Japanese scripts.
- Keep the project cards editable as static content.
- Use placeholders for missing personal/contact details until the candidate supplies them.

## Open content inputs

- Candidate's name and preferred public-facing title.
- Contact email and professional profile links.
- Employment dates, if the candidate later wants a dated timeline.
- Any approved portrait, thumbnails, campaign banners, or other portfolio artifacts.
- Candidate review of the drafted Japanese copy.
