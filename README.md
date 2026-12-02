# CommerceHub Phase 2 — Authentication and React foundation

Local learning application. Django 5.2, DRF, Simple JWT, PostgreSQL 16, React 19, TypeScript, Vite, Tailwind CSS 4, Nginx and Docker Compose. Phase 1 accounts and volume retained; new accounts migration 0002 and Simple JWT blacklist migrations. Admin username login remains unchanged. Customer API uses email and password. See [setup](docs/SETUP_GUIDE.md).

## APIs
All paths below start `/api/auth/`. JSON requests; protected endpoints require `Authorization: Bearer <access>`.

| Method | Path | Function |
|---|---|---|
| POST | register/ | username, email, password, optional first_name/last_name |
| POST | login/ | email, password; returns access and refresh |
| POST | refresh/ | refresh; rotates and blacklists previous refresh |
| POST | logout/ | refresh; blacklists own refresh |
| GET/PATCH | profile/ | read account; edit names |
| GET/POST | addresses/ | list/create own addresses |
| GET/PATCH/PUT/DELETE | addresses/{id}/ | manage own address |
| POST | password/change/ | old_password, password; revokes refresh tokens |
| POST | password/reset/ | email; generic response |
| POST | password/reset/confirm/ | uid, token, password |

## Concepts
AbstractUser preserves username authentication; DRF serializers validate inputs; ModelViewSet and router expose address CRUD; owner-scoped querysets prevent cross-account access; atomic password changes and row locks protect reset token reuse; Django reset tokens expire after 30 minutes; Simple JWT issues 5-minute access and 1-day refresh tokens, rotates refresh and blacklists old ones. Password changes revoke outstanding refresh tokens and password-hash checks invalidate access tokens. Logout alone does not immediately invalidate already-issued access tokens. Nginx serves React and proxies same-origin API requests. React stores tokens in memory (reload requires sign-in), theme only in localStorage. Protected routes are UI convenience, not authorization; backend enforces access. Reset email goes to console logs in development; do not share logs containing links. No email verification, SMTP, production TLS, distributed throttling or strict case-insensitive database email constraint yet. Existing case-variant email duplicates are rejected at login; registration lowercases emails. Refresh rotation is not a strict concurrent replay guarantee. No product/order modules yet. Dependencies use bounded ranges, npm lockfile not generated due unavailable registry.

## Verification
Static Python compilation, TypeScript transpilation, Compose YAML and ZIP checks; two Node helper tests executed. Backend runtime, PostgreSQL migration, full frontend build/typecheck and browser integration must be validated locally. 18 backend tests expected (10 existing + 8 new). Frontend tests cover helpers, not browser rendering.

## Phase 3 — Enterprise RBAC
Additive accounts migration 0003_auditevent; startup runs seed_roles after migrate. Managed groups are Super Admin, Store Manager, Inventory Manager, Support Staff and Customer. Seeding resets permissions of these five managed groups to the declared policy; existing non-managed groups remain intact. Existing ungrouped non-superusers receive Customer; new registrations receive Customer. Only Django superusers can assign Super Admin. Delegated administrators cannot change protected staff, superusers, themselves, other enterprise administrators or users with external groups/direct permissions. Business roles currently access the enterprise shell and matrix; product/order/stock permissions are future work. Django superuser retains unrestricted Django Admin access. Group assignment does not grant is_staff. Audit covers enterprise API mutations, not Django Admin or shell changes. User deactivation blacklists outstanding refresh tokens; inactive accounts cannot authenticate. React uses the existing memory-only JWT session.

Endpoints under `/api/enterprise/`: GET access/, dashboard/, matrix/, users/?q=&role=&active=&page=, audit/; PATCH users/{id}/ with role and/or is_active. Lists use 20 records per page. Dashboard totals are real user and audit counts, admin only. No fabricated sales data. React route `/enterprise` is protected by session and server access checks. Sidebar, search, filters, pagination, role assignment and audit view share existing themes.

Phase 3 verification: 26 backend tests included, five Node helper tests. Static checks do not establish runtime correctness. No npm lockfile or production deployment. Django Admin mutations are outside the enterprise audit scope.
