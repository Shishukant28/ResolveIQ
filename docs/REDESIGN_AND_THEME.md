# ResolveIQ AI — UI redesign notes

This update applies a restrained premium enterprise visual system without changing application routes, API contracts, authentication, role permissions, ticket lifecycle logic, or chatbot services.

## Included
- Persistent Light / Dark mode toggle in the public landing header and authenticated desktop/mobile navigation.
- Theme preference stored locally in `localStorage` (`resolveiq_theme`).
- Refined workspace surfaces, sidebar, spacing, borders, shadows, hover states, and responsive breakpoints.
- Smooth scrolling, route entrance transitions, scroll progress indicator, tap feedback, and skeleton shimmer styling.
- Branded session-verification loading screen.
- Reduced-motion support remains enabled through the global `prefers-reduced-motion` media query.
- Windows setup, start, and stop scripts under `scripts/` for local development without Figma.

## Run locally (Windows)
1. Install Python 3.10+ and Node.js 18+.
2. Extract the project and open the `ResolveIQ-AI-Redesigned` folder in VS Code.
3. Run `scripts\\setup.bat` once to create the backend virtual environment and install Python and frontend dependencies.
4. Run `scripts\\start.bat` to launch the API and Vite frontend, then open `http://127.0.0.1:5173`.
5. Use `scripts\\stop.bat` to stop local development servers.

The first setup needs an internet connection to download dependencies. Once installed, the app's local backend/chatbot operation does not require a hosted AI API.

## Verification
- Backend acceptance and chatbot tests: **21 passed**.
- Frontend production build was not run in this environment because npm dependency installation timed out. Run `npm run build` from `frontend/` after `scripts\\setup.bat` completes on your machine.

## Scroll, Analytics and Navigation Stability Patch (November 2026)

- Desktop workspace now uses a bounded viewport with a dedicated, touch-friendly main-content scroll region; mobile uses normal document scrolling so touch gestures and browser scrolling work naturally.
- Scroll progress tracks the active scroll surface and each route opens at the top.
- Analytics chart input is normalized before rendering, and unavailable analytics responses show an in-page message rather than leaving the user with an empty area.
- A route-level React rendering failure now displays a recovery screen with the error message and navigation/reload actions instead of an unexplained white page.

Backend regression tests: `python -m pytest backend/tests -q` (21 passed). Frontend production build could not be verified in this environment because `npm install` did not complete before timeout; run `scripts\\setup.bat` on the target Windows machine before starting the app.

## November 2026 visual and analytics hotfix
- Fixed the Analytics & Reports runtime crash by importing the missing Recharts `BarChart` component.
- Made Analytics chart axes, grid lines, and tooltips adapt to the active light/dark theme for readable contrast.
- Fixed the landing hero headline: its first line now has an explicit high-contrast gradient in both themes instead of becoming transparent in dark mode.
- Restyled the hero eyebrow and shared glass surfaces with consistent translucent fills, backdrop blur, fine borders, and restrained shadows.
- Verified backend regression suite: 21 tests passed. Frontend production build could not be run in this environment because dependency installation timed out.
