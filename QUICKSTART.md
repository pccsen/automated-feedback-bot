# Quick Start Guide

## 🚀 Get Started in 5 Minutes

### Step 1: Get Telegram Bot Token

1. Open Telegram and search for [@BotFather](https://t.me/botfather)
2. Send `/newbot` command
3. Follow instructions to create a bot
4. Copy the bot token

### Step 2: Configure Environment

```bash
# Copy example environment file
cp .env.example .env

# Edit .env and add your bot token
# TELEGRAM_BOT_TOKEN=your_token_here
```

### Step 3: Start Services

```bash
# Using Make (recommended)
make setup    # Copy .env.example if needed
make init-db  # Initialize database
make up       # Start all services

# Or using Docker Compose directly
docker-compose up -d
docker-compose exec api alembic upgrade head
```

### Step 4: Verify Everything Works

1. **Check services are running:**
   ```bash
   docker-compose ps
   ```

2. **Test API:**
   ```bash
   curl http://localhost:8000/health
   ```

3. **View API docs:**
   Open http://localhost:8000/docs in your browser

4. **Test bot:**
   - Find your bot on Telegram
   - Send `/start` command
   - Bot should respond with welcome message

### Step 5: Create Your First Purchase

```bash
curl -X POST "http://localhost:8000/api/v1/purchases" \
  -H "Content-Type: application/json" \
  -d '{
    "telegram_id": YOUR_TELEGRAM_ID,
    "product_id": "prod_123",
    "purchase_date": "2024-01-15T10:30:00Z"
  }'
```

Replace `YOUR_TELEGRAM_ID` with your actual Telegram user ID (you can get it from [@userinfobot](https://t.me/userinfobot)).

### Step 6: Test Feedback Flow

1. Wait for scheduled message (or set `purchase_date` in the past to test immediately)
2. Bot will send rating request
3. Click a rating (1-5)
4. Send a comment
5. Check feedback via API:
   ```bash
   curl http://localhost:8000/api/v1/feedback
   ```

### Step 7: View Analytics

```bash
# Get JSON report
curl "http://localhost:8000/api/v1/admin/report?format=json"

# Get CSV report
curl "http://localhost:8000/api/v1/admin/report?format=csv" -o report.csv
```

## 📋 Common Commands

```bash
# View logs
make logs
# or
docker-compose logs -f [service_name]

# Restart a service
docker-compose restart [service_name]

# Stop all services
make down

# Clean everything (removes volumes)
make clean
```

## 🐛 Troubleshooting

**Bot not responding?**
- Check bot token in `.env`
- Check bot logs: `docker-compose logs bot`

**Database errors?**
- Ensure database is running: `docker-compose ps db`
- Run migrations: `make migrate`

**Celery not working?**
- Check Redis: `docker-compose ps redis`
- Check worker logs: `docker-compose logs celery_worker`

## 📚 Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Explore API endpoints at http://localhost:8000/docs
- Customize message templates via `/api/v1/admin/config`
- Adjust feedback intervals in `.env` file

