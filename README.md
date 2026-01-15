# NotifyX

A notification system with an HTTP API and Kafka-driven ingestion. Built with FastAPI and MongoDB. Notifications go through `pending` → `sent`/`failed`, and failed ones can be retried. Includes a small Kafka producer script for testing event-driven ingestion.

## Features

- Create, list, and count notifications by recipient
- Status tracking (`pending` / `sent` / `failed`) with retry
- Dual ingestion: HTTP API and Kafka consumer
- Persistence: MongoDB

## Architecture

- **notification-service**: FastAPI app, HTTP API on port 8000, also consumes Kafka events
- **kafka-producer**: Python script to send test events to Kafka

## Prerequisites

- Conda
- Docker (for local MongoDB), or your own MongoDB URI
- A Kafka broker (e.g. [Upstash](https://upstash.com)) and credentials

## Setup

### notification-service

```bash
cd notification-service
conda create -n notifyx-notification-service python=3.12 -y
conda activate notifyx-notification-service
pip install -r requirements.txt
cp .env.example .env   # fill in MONGODB_URI, KAFKA_USERNAME, KAFKA_PASSWORD
docker compose up -d mongo
uvicorn app.main:app --reload
```

Runs at `http://localhost:8000`.

### kafka-producer

```bash
cd kafka-producer
conda create -n notifyx-kafka-producer python=3.12 -y
conda activate notifyx-kafka-producer
pip install -r requirements.txt
cp .env.example .env   # fill in KAFKA_USERNAME, KAFKA_PASSWORD
python producer.py
```

## API

| Method | Path | Description |
|--------|------|-------------|
| POST   | `/notifications` | Create a notification |
| GET    | `/notifications/:recipientId` | List notifications for a recipient |
| GET    | `/notifications/:recipientId/count` | Count notifications for a recipient |
| GET    | `/notifications/id/:id` | Get a single notification |
| PATCH  | `/notifications/id/:id/retry` | Retry a failed notification |

**Create notification:**

```json
POST /notifications
{
  "content": "You received a pix!",
  "category": "finance",
  "recipient_id": "28cd390a-3c99-4ad5-9614-73e959da8db6"
}
```

A notification is created as `pending`; the Kafka consumer picks it up right after and marks it `sent` or `failed` (it only fails when `category` is `test-failure` — a fixed rule for demoing retries).

## Kafka

- `notifications.send-notification` — external topic, same shape as the POST body
- `notifications.created` — internal topic, published after every create, triggers the sent/failed processing step

## Testing

```bash
cd notification-service
pip install -r requirements-dev.txt
pytest
```

## License

See repository license.
