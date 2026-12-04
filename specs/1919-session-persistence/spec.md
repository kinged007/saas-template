# Feature Specification: Session persistence across reload

**Issue**: #1919  **Status**: Draft  **Areas**: area:web-app

## User Scenarios and Testing

### User Story 1 - Stay signed in across browser reload (Priority: P1)

A user signs in, navigates the site, then reloads the page seconds later while
their access token is still valid. They remain signed in on the same page and
are never asked to sign in again.

**Independent test**: sign in, wait a few seconds, reload. The app shows the
authenticated page, not the sign-in page, with no credential prompt.

**Acceptance scenarios**:
1. Given a user signed in seconds ago with a still-valid access token, When
   they reload any authenticated page, Then they stay authenticated on that
   page with no sign-in prompt.
2. Given a signed-in user on a deep page (e.g. a settings page), When they
   reload, Then they remain on that page authenticated instead of landing on
   the sign-in page.

### User Story 2 - Silent restore when the access token expired (Priority: P1)

A user returns after their short-lived access token expired but their
longer-lived server cookie session is still alive. The app silently obtains a
fresh access token and keeps them signed in.

**Independent test**: sign in, let the access token expire while the cookie
session stays alive, reload. The app becomes authenticated without a sign-in
prompt and issues exactly one silent refresh request.

**Acceptance scenarios**:
1. Given the in-memory access token is expired but the cookie session is
   alive, When the app boots, Then it performs a silent refresh and the user
   is authenticated.
2. Given several data requests boot at once with an expired token, When the
   app restores the session, Then only one refresh exchange is sent for all
   of them.

### User Story 3 - Clean sign-out when the session is truly dead (Priority: P2)

A visitor with no session, or a user whose cookie session expired or was
revoked, is taken to the sign-in page exactly once without refresh loops or
repeated network attempts.

**Independent test**: boot with no prior sign-in, and boot with a dead cookie
session. The first shows sign-in with no refresh request; the second shows
sign-in after a single failed refresh and then stops.

**Acceptance scenarios**:
1. Given a visitor who never signed in on this browser, When they load the
   app, Then they see the sign-in page and the app sends no refresh request.
2. Given a cookie session that the server rejects (expired or revoked), When
   the app boots, Then it redirects to the sign-in page once and makes no
   further refresh attempts.

## Requirements

- **FR-001**: The app MUST keep a user authenticated across a page reload
  while their session is still valid, without asking for credentials again.
- **FR-002**: The app MUST attempt a single silent refresh on boot when there
  is no in-memory access token but there is a signed-in marker from a prior
  sign-in, before declaring the user signed out.
- **FR-003**: The app MUST honor the access token expiry claim when deciding
  whether the token is expired, allowing a small clock-skew tolerance; a
  still-valid token MUST NOT be treated as expired and an expired token MUST
  be refreshed before use.
- **FR-004**: The app MUST NOT send a refresh request on boot when there is
  no signed-in marker (visitor never signed in, or signed out).
- **FR-005**: The app MUST send at most one refresh exchange for concurrent
  boot-time callers (authentication check plus in-flight data retries),
  sharing the result among them.
- **FR-006**: The app MUST transition to signed-out exactly once when the
  silent refresh fails, redirecting to the sign-in page without retry loops.
- **FR-007**: Sign-out MUST clear the local session state (in-memory token,
  signed-in marker, cached identity) so a later boot does not attempt a
  refresh for the ended session.
- **FR-008**: The silent refresh MUST resolve within a bounded time so boot
  always settles to either authenticated or sign-in, never an indefinite
  loading state.

## Acceptance Criteria

- **AC-1**: Sign in, reload within seconds with a still-valid access token:
  the user stays authenticated on the same page with no sign-in prompt
  (covers FR-001).
- **AC-2**: Reload with no in-memory token but a live cookie session and a
  signed-in marker: the app sends exactly one silent refresh and the user is
  authenticated (covers FR-002, FR-005).
- **AC-3**: A token whose expiry claim is in the future (beyond the skew
  tolerance) is treated as valid and sent as-is; a token whose expiry claim
  has passed is refreshed before use (covers FR-003).
- **AC-4**: Boot with no signed-in marker sends zero refresh requests and
  shows the sign-in page (covers FR-004).
- **AC-5**: Three or more simultaneous authenticated requests during boot
  with an expired token produce exactly one refresh network request
  (covers FR-005).
- **AC-6**: Boot with a server-rejected cookie session redirects to the
  sign-in page exactly once, with no repeated refresh requests afterward
  (covers FR-006).
- **AC-7**: After explicit sign-out, a subsequent boot sends no refresh
  request and stays on the sign-in page (covers FR-007).
- **AC-8**: A stalled refresh network request still settles boot to either
  authenticated or sign-in within the documented bound (covers FR-008).

## Edge Cases

- Token expiry arrives mid-session: an in-flight request that fails with
  unauthorized retries once after a refresh; a server reply stating the
  session is revoked signs out immediately with no refresh attempt.
- Unparseable access token: expiry cannot be determined, so the token is
  sent and the server decides (no client-side logout on parse failure).
- Clock skew between client and server: a small tolerance avoids treating a
  just-issued token as expired.
- Storage blocked or partitioned (e.g. sandboxed iframe, private mode): the
  signed-in marker may not persist, so reload may show sign-in; the app must
  not crash or loop.
- Cookie not sent (third-party blocking, Secure flag over plain http,
  cross-origin without credentials, proxy stripping): the silent refresh
  fails and the app follows the dead-session path once.
- Sign-out races a refresh already in flight: the in-flight success must not
  resurrect the ended session.
- Multiple tabs refreshing at once: only one exchange wins; losing tabs must
  not be misread as a token-theft attack by this fix (grace-period behavior
  for sibling tabs stays out of scope).

## Out of Scope

- Changing access or refresh token lifetimes or rotation policy on the
  server.
- Changing where tokens are stored (memory vs persistent storage, cookie
  vs header transport).
- Sibling-tab sign-in continuity after rotation (grace period).
- Stale-logout and revoked-session messaging details beyond the single
  redirect covered here.
- Cookie opt-in transport variants and header-based session flows.
- Token-replay compromise detection and revocation messaging.
- End-to-end test helpers for session routes.

## Clarifications

- None. The description plus the triage summary settle scope: reload seconds
  after sign-in must not drop the session, expiry handling must honor the
  token expiry claim, and the related narrower issues above stay out of
  scope. No open questions.
