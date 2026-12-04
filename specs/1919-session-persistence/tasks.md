# Tasks: session persistence across reload (#1919)

Phases: Setup and tests first, Implementation, Polish. `[P]` marks tasks that
can run in parallel with neighbours (different files, no dependency). Every
AC appears in at least one task; every task names an AC or a polish purpose.

## Setup and tests first

- [ ] T001 [P] [AC-4] apps/web/src/utils/storage.ts — failing test: boot with no `sessionHint` marker sends zero refresh requests (marker gate in `ensureSession()`).
- [ ] T002 [P] [AC-7] apps/web/src/providers/authProvider.ts — failing test: after `logout()` (`clearForUser` path), boot sends no refresh and stays on sign-in.
- [ ] T003 [P] [AC-3] apps/web/src/providers/dataProvider.ts — failing tests: `isAccessTokenExpired` honors `exp` with skew (future-`exp` sent as-is, past-`exp` refreshed before use, unparseable sent without client-side logout).
- [ ] T004 [AC-1] apps/web/src/providers/authProvider.ts — failing test: reload with still-valid session restores authenticated state on the same page with no credential prompt (`check()` + `getIdentity()` boot ordering).
- [ ] T005 [AC-2] apps/web/src/providers/dataProvider.ts — failing test: boot with no in-memory token but marker + live cookie sends exactly one silent refresh and authenticates (`ensureSession()` / `tryRefresh()`).
- [ ] T006 [AC-5] apps/web/src/providers/dataProvider.ts — failing test: 3+ simultaneous boot-time callers with expired token produce exactly one refresh POST (shared `refreshPromise` single-flight).
- [ ] T007 [AC-6] apps/web/src/providers/dataProvider.ts — failing test: server-rejected cookie session redirects to sign-in exactly once with no further refresh attempts (`forceLogout()` + `session revoked` fast path + `onError()`).
- [ ] T008 [AC-8] apps/web/src/providers/dataProvider.ts — failing test: stalled refresh POST settles boot to authenticated-or-sign-in within the documented bound (timeout path).

## Implementation

- [ ] T009 [AC-4,AC-7] apps/web/src/utils/storage.ts — fix `sessionHint`/`tokenStore` lifecycle so every session-establishing path sets the marker and only session-ending paths (`clear`, `clearForUser`, `onError`) clear it.
- [ ] T010 [AC-1,AC-2] apps/web/src/providers/authProvider.ts — fix boot restore: `check()` silent-refresh trigger and `getIdentity()` so it ensures the session instead of returning `null` before the refresh settles.
- [ ] T011 [AC-2,AC-3,AC-5,AC-8] apps/web/src/providers/dataProvider.ts — fix `ensureSession()` / `tryRefresh()` single-flight, refresh-before-send on expired token, and bounded timeout; keep the `capturedAccess` sign-out-race guard.
- [ ] T012 [AC-6] apps/web/src/providers/dataProvider.ts — fix dead-session path: single `forceLogout()` redirect with `returnToStore` replay, `session revoked` fast path, no retry loops.
- [ ] T013 [P] [AC-5] apps/web/src/providers/refreshLock.ts — only if T006 proves cross-tab double refresh: adjust `withRefreshLock` usage so the losing tab does not issue a second rotation; otherwise leave untouched.
- [ ] T014 [P] [AC-1,AC-2] apps/web/src/utils/credentialPost.ts — only if the marker audit finds a credential path gap: keep `postCredentials` reset ordering covering the marker; otherwise leave untouched.

## Polish

- [ ] T015 [polish] apps/web/src/providers/authProvider.ts — re-run full AC test set plus `cd apps/web && npm test` (web-test) until green.
- [ ] T016 [polish] apps/web/src/providers/dataProvider.ts — smoke test via `make dev` (api :8000, web :5173): sign in, reload seconds later stays authenticated; expired-token reload restores silently; sign-out reload stays signed out.
- [ ] T017 [polish] specs/1919-session-persistence/plan.md — run quality gate `cd apps/web && npm run build` (web-build: `tsc --noEmit` + Vite) and confirm tracked files end with a newline; no api/db checks needed (web-only change).
