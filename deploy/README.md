# Deployment runbook

Vanguard runs on one Ubuntu server with Docker Compose: the database, the API with the browser worker, the web app, the test sites, and Caddy in front for HTTPS. The same Compose file runs locally; `deploy/compose.prod.yml` adds the production settings.

## 1. The server
- Ubuntu Server 24.04 LTS, at least 2 vCPUs and 4 GB RAM (Azure B2s), 30 GB disk.
- Inbound ports 22 (SSH), 80 and 443 only.
- SSH login as user `vanguard` with a key, never a password.

## 2. First-time setup (on the server)
```bash
ssh -i ~/.ssh/vanguard_azure vanguard@<server-ip>

# Docker
curl -fsSL https://get.docker.com | sudo sh
sudo usermod -aG docker vanguard && exit          # log in again so the group applies

# Swap, so building the web app and the sites fits in 4 GB
sudo fallocate -l 4G /swapfile && sudo chmod 600 /swapfile && sudo mkswap /swapfile
sudo swapon /swapfile && echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab

# The code
git clone https://github.com/FaatehHaneef/Vanguard.git ~/Vanguard && cd ~/Vanguard
```

Create `~/Vanguard/.env` from `.env.example`. Copy the secret values over SSH; never commit them:
- `VANGUARD_HOST=<server-ip>.sslip.io` (for example `20.10.30.40.sslip.io`). This free name always resolves to the server's IP, so Caddy can get an HTTPS certificate without a domain.
- The Gemini and Groq keys: `VANGUARD_GEMINI_API_KEYS`, `VANGUARD_GEMINI_MODELS`, `VANGUARD_OPENAI_COMPATIBLE`, `GROQ_API_KEY`, `GROQ_API_KEY2`, `VANGUARD_ENABLED_PROVIDERS`.
- Tallowmere's sandbox keys in `apps/tallowmere/.env.local`.

## 3. Start, update, stop
```bash
cd ~/Vanguard
docker compose -f docker-compose.yml -f deploy/compose.prod.yml up -d --build   # start or update
docker compose -f docker-compose.yml -f deploy/compose.prod.yml ps              # status
docker compose -f docker-compose.yml -f deploy/compose.prod.yml logs -f api     # API logs
docker compose -f docker-compose.yml -f deploy/compose.prod.yml down            # stop (data kept)
```
The product is at `https://<server-ip>.sslip.io`, and the API at `https://<server-ip>.sslip.io/api` (OpenAPI docs at `/api/docs`).

**Updating:** pull and rebuild with the first command. The GitHub Actions workflow **Deploy** does this automatically after CI passes on `main`, or on demand from the Actions tab. It needs two repository secrets: `DEPLOY_HOST` (the server's IP) and `DEPLOY_SSH_KEY` (the private key). Without them it skips.

## 4. Checks after a deployment
- `https://<host>/api/health` returns `{"status": "ok", ...}`.
- The lobby loads; one short trial runs and its run page shows the live view.
- `https://<host>/observability` lists the trial's model calls.

## 5. Backups
The database lives in the Docker volume `vanguard_db-data`. Back it up before each update:
```bash
docker compose exec -T db pg_dump -U vanguard vanguard > ~/backup-$(date +%F).sql
```

## 6. Cost
On Azure for Students the B2s server uses about US$1 a day from the $100 credit. Stop it from the Azure portal when the evaluation period ends.
