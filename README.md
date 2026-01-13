# Automated Feedback Bot

An MVP of an automated user feedback collection service using a Telegram bot. The system collects feedback after purchases and generates aggregated analytics reports.

## 🏗️ Architecture

- **Backend API**: FastAPI for REST endpoints
- **Telegram Bot**: aiogram for bot interactions
- **Database**: PostgreSQL with SQLAlchemy ORM
- **Migrations**: Alembic for database schema management
- **Task Queue**: Celery + Redis for scheduled message sending
- **Containerization**: Docker + docker-compose

## 📁 Project Structure

```
automated-feedback-bot/
├── backend/
│   └── app/
│       ├── main.py              # FastAPI application
│       ├── config.py             # Configuration settings
│       ├── database.py           # Database connection
│       ├── models/               # SQLAlchemy models
│       ├── schemas/              # Pydantic schemas
│       ├── routers/              # API route handlers
│       ├── services/             # Business logic services
│       └── workers/              # Celery workers
├── bot/
│   ├── bot.py                    # Bot initialization
│   ├── handlers/                 # Message handlers
│   └── keyboards/                # Inline keyboards
├── alembic/                      # Database migrations
├── docker-compose.yml            # Docker services configuration
├── Dockerfile                    # Docker image definition
└── requirements.txt              # Python dependencies
```

## 🚀 Quick Start

### Prerequisites

- Docker and Docker Compose
- Telegram Bot Token (get it from [@BotFather](https://t.me/botfather))

### Setup Steps

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd automated-feedback-bot
   ```

2. **Create environment file**
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` and add your Telegram bot token:
   ```
   TELEGRAM_BOT_TOKEN=your_bot_token_here
   ```

3. **Start services with Docker Compose**
   ```bash
   docker-compose up -d
   ```

4. **Run database migrations**
   ```bash
   docker-compose exec api alembic upgrade head
   ```

5. **Verify services are running**
   ```bash
   docker-compose ps
   ```

   You should see:
   - `feedback_bot_db` - PostgreSQL database
   - `feedback_bot_redis` - Redis cache
   - `feedback_bot_api` - FastAPI backend
   - `feedback_bot_telegram` - Telegram bot
   - `feedback_bot_celery_worker` - Celery worker
   - `feedback_bot_celery_beat` - Celery scheduler

## 📡 API Endpoints

### Base URL
- Local: `http://localhost:8000`
- API Docs: `http://localhost:8000/docs`

### Purchase Endpoint

**Create Purchase**
```http
POST /api/v1/purchases
Content-Type: application/json

{
  "telegram_id": 123456789,
  "product_id": "prod_123",
  "purchase_date": "2024-01-15T10:30:00Z"
}
```

**Response:**
```json
{
  "id": 1,
  "user_id": 1,
  "product_id": "prod_123",
  "purchase_date": "2024-01-15T10:30:00Z",
  "created_at": "2024-01-15T10:30:00Z"
}
```

### Feedback Endpoints

**Get All Feedbacks**
```http
GET /api/v1/feedback?skip=0&limit=100
```

**Get Feedback by ID**
```http
GET /api/v1/feedback/{feedback_id}
```

### Admin Endpoints

**Get Analytics Report (JSON)**
```http
GET /api/v1/admin/report?start_date=2024-01-01T00:00:00Z&end_date=2024-01-08T00:00:00Z&format=json
```

**Get Analytics Report (CSV)**
```http
GET /api/v1/admin/report?format=csv
```

**Response (JSON):**
```json
{
  "period_start": "2024-01-01T00:00:00Z",
  "period_end": "2024-01-08T00:00:00Z",
  "total_feedback_count": 150,
  "average_rating": 4.2,
  "rating_distribution": {
    "1": 5,
    "2": 10,
    "3": 25,
    "4": 50,
    "5": 60
  },
  "most_frequent_keywords": [
    {"keyword": "excellent", "count": 45},
    {"keyword": "great", "count": 30},
    {"keyword": "good", "count": 25}
  ],
  "total_users": 120,
  "feedback_rate": 80.0
}
```

**Get Configuration**
```http
GET /api/v1/admin/config
```

**Update Configuration**
```http
PATCH /api/v1/admin/config
Content-Type: application/json

{
  "feedback_interval_m": 3,
  "feedback_interval_n": 7,
  "feedback_interval_k": 14,
  "rating_message_template": "Please rate our service from 1 to 5",
  "comment_message_template": "Thank you for your rating! Please share your feedback:"
}
```

## 🤖 Telegram Bot Flow

1. **Purchase Event**: When a purchase is created via API, the system schedules feedback messages at M, N, K day intervals (default: 3, 7, 14 days).

2. **Rating Request**: At the scheduled time, the bot sends a message asking for a rating (1-5) with inline keyboard buttons.

3. **Rating Selection**: User clicks a rating button (1-5).

4. **Comment Request**: After rating, the bot asks for a text comment.

5. **Feedback Saved**: Rating and comment are saved to the database. Duplicate feedback for the same purchase is prevented.

## 🔧 Configuration

### Environment Variables

- `TELEGRAM_BOT_TOKEN` - Your Telegram bot token (required)
- `DATABASE_URL` - PostgreSQL connection string
- `REDIS_URL` - Redis connection string
- `FEEDBACK_INTERVAL_M` - First feedback interval in days (default: 3)
- `FEEDBACK_INTERVAL_N` - Second feedback interval in days (default: 7)
- `FEEDBACK_INTERVAL_K` - Third feedback interval in days (default: 14)
- `RATING_MESSAGE_TEMPLATE` - Message template for rating requests
- `COMMENT_MESSAGE_TEMPLATE` - Message template for comment requests

## 📊 Database Models

### User
- `id` - Primary key
- `telegram_id` - Unique Telegram user ID
- `username` - Telegram username (optional)
- `created_at`, `updated_at` - Timestamps

### Purchase
- `id` - Primary key
- `user_id` - Foreign key to User
- `product_id` - Product identifier
- `purchase_date` - Purchase timestamp
- `created_at` - Record creation timestamp

### Feedback
- `id` - Primary key
- `user_id` - Foreign key to User
- `purchase_id` - Foreign key to Purchase (optional)
- `rating` - Rating from 1 to 5
- `comment` - Text comment (optional)
- `created_at` - Feedback timestamp
- Unique constraint on (user_id, purchase_id)

### MessageLog
- `id` - Primary key
- `user_id` - Foreign key to User
- `purchase_id` - Foreign key to Purchase (optional)
- `message_type` - Type of message (rating_request, comment_request, reminder)
- `sent_at` - Message send timestamp
- `answered` - Whether user responded
- `interval_days` - Which interval this message was for (M, N, or K)

## 🔄 Development

### Running Locally (without Docker)

1. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up PostgreSQL and Redis** (or use Docker for these only)

3. **Run migrations**
   ```bash
   alembic upgrade head
   ```

4. **Start FastAPI server**
   ```bash
   uvicorn backend.app.main:app --reload
   ```

5. **Start Telegram bot** (in another terminal)
   ```bash
   python -m bot.bot
   ```

6. **Start Celery worker** (in another terminal)
   ```bash
   celery -A backend.app.workers.send_messages worker --loglevel=info
   ```

7. **Start Celery beat** (in another terminal)
   ```bash
   celery -A backend.app.workers.send_messages beat --loglevel=info
   ```

### Database Migrations

**Create a new migration**
```bash
alembic revision --autogenerate -m "Description of changes"
```

**Apply migrations**
```bash
alembic upgrade head
```

**Rollback migration**
```bash
alembic downgrade -1
```

## 📝 Example Usage

### 1. Create a Purchase

```bash
curl -X POST "http://localhost:8000/api/v1/purchases" \
  -H "Content-Type: application/json" \
  -d '{
    "telegram_id": 123456789,
    "product_id": "prod_123",
    "purchase_date": "2024-01-15T10:30:00Z"
  }'
```

This will:
- Create/update the user
- Create the purchase record
- Schedule feedback messages at 3, 7, and 14 days

### 2. Get Analytics Report

```bash
curl "http://localhost:8000/api/v1/admin/report?format=json"
```

### 3. Export Report as CSV

```bash
curl "http://localhost:8000/api/v1/admin/report?format=csv" -o report.csv
```

## 🧪 Testing the Bot

1. Start all services with `docker-compose up -d`
2. Find your bot on Telegram (search for the bot username you set with BotFather)
3. Send `/start` to the bot
4. Create a purchase via API with your Telegram ID
5. Wait for the scheduled message (or manually trigger by adjusting purchase_date in the past)
6. Click a rating button
7. Send a comment
8. Check the feedback via API

## 🐛 Troubleshooting

### Bot not responding
- Check that `TELEGRAM_BOT_TOKEN` is set correctly
- Verify bot container is running: `docker-compose ps`
- Check bot logs: `docker-compose logs bot`

### Database connection errors
- Ensure PostgreSQL is running: `docker-compose ps db`
- Check database logs: `docker-compose logs db`
- Verify `DATABASE_URL` in `.env`

### Celery tasks not running
- Check Redis is running: `docker-compose ps redis`
- Verify Celery worker logs: `docker-compose logs celery_worker`
- Verify Celery beat logs: `docker-compose logs celery_beat`

## 📦 Production Considerations

For production deployment, consider:

1. **Security**
   - Use environment variables for secrets
   - Enable HTTPS for API
   - Restrict CORS origins
   - Add authentication to admin endpoints

2. **Database**
   - Use connection pooling
   - Set up database backups
   - Monitor query performance

3. **Monitoring**
   - Add logging aggregation (e.g., ELK stack)
   - Set up health checks
   - Monitor Celery task queue

4. **Scaling**
   - Use multiple Celery workers
   - Consider message queue alternatives (RabbitMQ)
   - Add load balancing for API

## 📄 License

This project is part of TechE | Alan Technologies.

## 🤝 Contributing

1. Create a feature branch
2. Make your changes
3. Test thoroughly
4. Submit a pull request

---

**Built with ❤️ using FastAPI, aiogram, and PostgreSQL**
