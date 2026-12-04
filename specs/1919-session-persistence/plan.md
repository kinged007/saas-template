# Plan: session persistence across reload (#1919)

Spec: `specs/1919-session-persistence/spec.md` (Draft, area:web-app). No
plan-check revise verdict exists (2 comments: triage summary + spec summary),
so this plan is written fresh from the spec, not as a revision.

## Approach

The access token lives in module memory only (`tokenStore` in
`apps/web/src/utils/storage.ts`), so every reload starts with no token and
depends on one silent refresh (`check()` → `ensureSession()` → `tryRefresh()`
POST `/auth/refresh` with the HttpOnly cookie). The reported symptom — reload
seconds after sign-in drops the session — means that restore path fails or
never runs, and the app then treats a live session as signed out.

The fix stays in the web session layer. Backend token lifetimes, rotation
policy, and token storage medium are out of scope (spec Out of Scope); backend
files (`apps/api/src/api/routes/auth.py`,
`apps/api/src/core/security/cookies.py`,
`apps/api/src/core/security/tokens.py`) are read-only context for cookie
delivery (Secure/SameSite/path/domain) and refresh-endpoint behavior.

Diagnosis order (cheapest, most likely first — implementer confirms with code
reading and failing tests before changing behavior):

1. Boot ordering: `check()` does the silent refresh, but `getIdentity()`
   returns `null` immediately when there is no in-memory token, without
   ensuring the session first. Confirm whether refine resolves the
   `Authenticated` guard / identity query from that `null` before `check()`'s
   refresh settles, which would bounce a live session to `/login`.
2. Marker lifecycle: `sessionHint` gates the boot refresh (`ensureSession()`
   returns `false` without a POST when the marker is absent). Audit every path
   that sets it (`tokenStore.setTokens`) versus clears it (`tokenStore.clear`,
   `tokenStore.clearForUser`, `authProvider.onError`, `forceLogout`): login,
   register, 2FA verify, OAuth exchange, refresh success, logout. One path
   that establishes a session without setting the marker reproduces "reload
   seconds after login drops the session" exactly.
3. Cookie delivery: confirm the refresh POST actually carries the cookie —
   same-origin `API_URL` (`/api/v1` via the Vite `"/api/"` proxy) with
   `withCredentials`, versus a `VITE_API_URL` cross-origin override; cookie
   `Secure` over plain http, `SameSite`, path/domain, and proxy stripping.
   Read `cookies.py` + `auth.py`, reproduce with dev-server network log.
4. Expiry evaluation: `isAccessTokenExpired` (`atob` payload parse, `exp`
   seconds vs ms, 10s skew buffer, unparseable → send and let the server
   decide). A just-issued token evaluated as expired causes a needless refresh
   on every boot (rotation churn, double-refresh risk); an expired token
   evaluated as valid causes a 401-then-retry instead of refresh-before-use.
5. Single-flight: `refreshPromise` shares one exchange across concurrent
   in-tab callers, but `withRefreshLock` serializes cross-tab callers by
   queueing (exclusive lock) rather than sharing the result — confirm the
   losing tab does not issue a second rotation with an already-rotated cookie
   (read as replay → revoke). Keep the in-tab promise-sharing; change lock
   usage only if the failing test proves a double POST.
6. Death/race handling: `forceLogout` acts only when a token is present and
   records `returnToStore` before the full-page bounce; `onError` clears the
   marker so the next `check()` short-circuits. Confirm a dead session settles
   exactly once with no retry loop, a stalled refresh settles within its bound
   (current 15s timeout), and an in-flight refresh success cannot resurrect a
   session the user just ended (the `capturedAccess` guard).

Why this design: it keeps the smallest complete change — one restore path,
one marker, one shared refresh promise — and fixes the root cause in shared
code (`dataProvider.ts` / `authProvider.ts` / `storage.ts`) instead of adding
options, config, new storage, or backend changes nobody asked for.

## Files to change

- `apps/web/src/providers/authProvider.ts` — `check()` silent-restore trigger
  and `getIdentity()` boot behavior (ensure session before returning `null`);
  `logout()` / `onError()` marker + cache clearing stays consistent.
- `apps/web/src/providers/dataProvider.ts` — request interceptor
  (`isAccessTokenExpired` refresh-before-send), `ensureSession()` /
  `tryRefresh()` single-flight + timeout, response-interceptor 401 retry vs
  `forceLogout()` (single redirect, `returnToStore` replay, `session revoked`
  fast path).
- `apps/web/src/utils/storage.ts` — `tokenStore` (`getAccess`, `setTokens`,
  `clear`, `clearForUser`) + `sessionHint` (`get`/`set`/`clear`) lifecycle so
  every session-establishing path sets the marker and only session-ending
  paths clear it; `resetSessionState` ordering stays intact.
- `apps/web/src/providers/refreshLock.ts` — `withRefreshLock` /
  `hasRefreshLock` only if the failing test proves cross-tab double refresh;
  otherwise untouched.
- `apps/web/src/utils/credentialPost.ts` — `postCredentials` reset ordering
  only if the marker audit finds a gap on a credential path; otherwise
  untouched.
- Existing colocated unit tests (`apps/web/src/utils/storage.test.ts`,
  `apps/web/src/providers/refreshLock.test.ts`, plus interceptor/refresh
  coverage colocated with the provider under test per the repo `*.test.ts`
  pattern using plain `.ts` modules, relative `./x.ts` imports, no `@/`
  alias) — extended first, per AC, before behavior changes.

Backend files are context only (no change):
`apps/api/src/api/routes/auth.py`, `apps/api/src/core/security/cookies.py`,
`apps/api/src/core/security/tokens.py`.

## Data and contract changes

None. No public interfaces, persisted schemas, config, or dependencies change.
No new env vars. The `/auth/refresh` request/response shape, the HttpOnly
cookie transport, and the in-memory access token stay as-is. The refresh
timeout value (currently 15s in `tryRefresh()`) is documented as the AC-8
bound if kept; any change to it is a one-line constant change, not a
contract change.

## Test plan

Tests first (before behavior changes), one failing test per AC, run with the
documented web commands (`cd apps/web && npm test` — `node --test`,
stdlib only; `cd apps/web && npm run build` runs `tsc --noEmit` + Vite):

- AC-1 (valid token survives reload): boot with a still-valid token +
  marker + live cookie restores authenticated state on the same page with no
  credential prompt and (per FR-001/FR-002 intent) no unnecessary refresh.
- AC-2 (expired token + live cookie): boot with no in-memory token but marker
  set performs exactly one silent refresh and authenticates.
- AC-3 (expiry honored): future-`exp` token (beyond skew) is sent as-is with
  no pre-refresh; past-`exp` token is refreshed before use; unparseable token
  is sent and the server decides.
- AC-4 (visitor): boot with no marker sends zero refresh requests and shows
  sign-in.
- AC-5 (concurrency): 3+ simultaneous boot-time callers with an expired token
  produce exactly one refresh network request (mock the POST, count calls).
- AC-6 (dead session): server-rejected cookie → single redirect to sign-in,
  no further refresh attempts.
- AC-7 (signed out): after explicit sign-out, boot sends no refresh and stays
  on sign-in.
- AC-8 (stalled refresh): blocked refresh POST still settles boot to
  authenticated-or-sign-in within the documented bound (fake timers).

Smoke test (smallest real run of the built artifact, per repo docs): `cd
apps/web && npm run build`, then `make dev` (api :8000, web :5173 per
`AGENTS.md`; override with `API_PORT=`/`WEB_PORT=` if taken) and manually
sign in → reload seconds later → stays authenticated on the same page; reload
with expired access token → silent restore; sign out → reload stays on
sign-in. No e2e suite required for this change (Playwright `test:e2e` is
optional; repo docs require it only for flows the docs demand).

Quality gate (from `AGENTS.md` + `.agents/areas/web-app.md` + CI): `cd
apps/web && npm run build` (web-build: typecheck + build) and `cd apps/web
&& npm test` (web-test). Web has no lint script. API lint/tests and `make
db-check` are unaffected (no api/db changes). Every tracked file ends with a
newline.

## Risks

- Touching the auth hot path can log users out or loop redirects; mitigated
  by failing-tests-first, single-flight preservation, and the smoke test.
- Over-fixing rotation/replay (sibling-tab grace, #924) or storage-medium
  changes (#137) expands scope; both are explicitly out of scope — stop at
  the single-exchange + single-redirect behavior the ACs pin.
- Cookie `Secure`/SameSite behavior differs between dev (http) and prod
  (https/nginx); verify against the dev proxy setup, not an absolute-URL
  override, and keep the fix transport-agnostic.
- Fake-timer and `navigator.locks` mocking can make AC-5/AC-8 tests
  environment-sensitive; follow the existing `refreshLock.test.ts` mock
  pattern (save/restore `navigator`) and keep time-bound assertions loose.

## Rollback

Revert the single PR (web-only change, no migrations, no persisted-schema
change). No data migration to undo; users re-authenticate on next load. If
the refresh-timeout constant changed, reverting restores the prior bound.
