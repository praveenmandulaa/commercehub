# Windows PowerShell setup — Phase 2

Use the existing project directory and `.env`. Do not run `docker compose down -v` or delete the PostgreSQL volume. Stop DocuMind if ports 3000/8000 are occupied.

```powershell
Set-Location 'E:\Projects\commercehub'
docker compose stop backend
Expand-Archive -Path "$HOME\Downloads\commercehub-phase2.zip" -DestinationPath 'E:\Projects\commercehub' -Force
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
docker compose config --quiet
docker compose up -d --build
docker compose ps
docker compose exec backend python manage.py check
docker compose exec backend python manage.py showmigrations accounts
docker compose exec backend python manage.py showmigrations token_blacklist
docker compose exec backend python manage.py makemigrations --check --dry-run
docker compose exec backend pip check
docker compose exec backend pytest -v --ds=config.settings.testing
```
Expected accounts 0001 and 0002 applied, 18 tests. Existing admin users remain. React http://localhost:3000; admin http://localhost:8000/admin/; Swagger http://localhost:8000/api/docs/. Admin uses username; storefront uses email. Register a new non-staff customer, login, edit profile, create/edit/delete address, change password, login again, logout, test protected route. Reload requires login by design. Test dark/light mode and narrow viewport. Reset password: submit email on /forgot-password, inspect `docker compose logs --tail=100 backend` privately, open the reset URL printed in the console email, choose new password; old reset link should fail. Never publish logs or credentials. Use a new password for previously disclosed accounts.

Frontend tests (requires Node 22; install dependencies for build):
```powershell
Set-Location frontend
npm test
npm install
npm run build
Set-Location ..
```
Commit generated package-lock.json after successful install; current Dockerfile uses npm install until lockfile is available. If API errors inspect backend logs; if frontend 502 restart frontend after backend is healthy. If migration fails, inspect error before changing database; never delete volume. Swagger assets require internet. Local console email is not real delivery. For production use HTTPS, secure session design, SMTP, distributed throttling, stronger secrets and security review.

## Phase 3 upgrade (Windows PowerShell)
Download commercehub-phase3.zip. Stop backend/frontend only; never delete the PostgreSQL volume.
```powershell
Set-Location 'E:\Projects\commercehub'
docker compose stop backend frontend
Expand-Archive -Path "$HOME\Downloads\commercehub-phase3.zip" -DestinationPath 'E:\Projects\commercehub' -Force
docker compose up -d --build
docker compose ps
docker compose exec backend python manage.py check
docker compose exec backend python manage.py showmigrations accounts
docker compose exec backend python manage.py makemigrations --check --dry-run
docker compose exec backend python manage.py seed_roles
docker compose exec backend pytest -v --ds=config.settings.testing
```
Expect accounts 0003_auditevent applied and 26 tests. Open localhost:3000, sign in with existing superuser email, click Enterprise. Register a separate customer, assign Store Manager from Users, sign in as that customer and verify restricted navigation. Verify customer direct access denied, protected superusers cannot be modified, audit records appear and real counts update. Django Admin localhost:8000/admin/ still uses username. Run `npm test` in frontend (five helper tests); `npm install` and `npm run build` for full local build. Do not share tokens or reset links. Commit only after local validation.
