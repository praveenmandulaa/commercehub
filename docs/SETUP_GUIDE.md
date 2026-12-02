# Windows PowerShell setup
Prerequisites: Docker Desktop running Linux containers, internet for first image/dependency download, PowerShell 5.1 or newer. Stop DocuMind if using port 8000; its volumes remain intact.

```powershell
Set-Location E:\Projects\documind-ai
docker compose stop
New-Item -ItemType Directory -Force E:\Projects\commercehub
Expand-Archive -Path "$HOME\Downloads\commercehub-phase1.zip" -DestinationPath E:\Projects\commercehub -Force
Set-Location E:\Projects\commercehub
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
docker compose config --quiet
docker compose up -d --build
docker compose ps
docker compose logs --tail=50 backend
```
Wait for healthy backend. Then:
```powershell
docker compose exec backend python manage.py check
docker compose exec backend python manage.py showmigrations accounts
docker compose exec backend python manage.py makemigrations --check --dry-run
docker compose exec backend python manage.py spectacular --validate --file /tmp/schema.yaml
docker compose exec backend pip check
docker compose exec backend ruff check --select E9,F63,F7,F82 .
docker compose exec backend pytest -v
Invoke-RestMethod http://localhost:8000/api/live/
Invoke-RestMethod http://localhost:8000/api/ready/
docker compose exec backend python manage.py createsuperuser
```
Expected: accounts.0001 applied, no migration drift, ten tests pass, live ok, ready ready. These are acceptance targets, not preverified results. If migration drift appears, inspect the generated migration before proceeding. Open http://localhost:8000/admin/ and http://localhost:8000/api/docs/. Create a test user in admin and verify duplicate email rejection. Swagger requires internet for CDN assets.

## Troubleshooting
- Port 8000 occupied: stop the other project or change the host-side port in compose.yaml.
- Database unhealthy: `docker compose logs db`; check credentials and existing volume. Changing .env does not change an initialized PostgreSQL password.
- Backend unhealthy: `docker compose logs backend`; inspect migration and dependency errors.
- Tests: default PostgreSQL container user can create test databases. Use only the local development database server.
- Rebuild after source changes: `docker compose up -d --build backend`.
- Stop: `docker compose stop`. Do not use `down -v` unless intentionally deleting all project data.

## Git checkpoint
```powershell
git init
git add .
git diff --cached --name-only
git commit -m "feat: CommerceHub Phase 1 Django foundation"
git branch -M main
```
Create an empty GitHub repository, then add its actual URL as origin and push. Never commit .env. No remote is created automatically.
