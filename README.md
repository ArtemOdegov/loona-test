# Loona Test — Event-Driven Booking System

Два сервиса (API и Booking) общаются через Kafka. База — PostgreSQL. Жизненный цикл: CREATED → CHECKING_AVAILABILITY → [CONFIRMED | REJECTED].

## Запуск

```bash
docker compose up --buildы
```

- API: http://localhost:8000
- Kafka: kafka:9092 (внутри сети докера)
- Postgres: localhost:5432 (user: app, pass: app, db: bookings)

## Эндпоинты

- POST /bookings — создать бронь
- GET /bookings/{bookingId} — получить бронь

Пример запроса:
```bash
curl -X POST http://localhost:8000/bookings \
  -H 'Content-Type: application/json' \
  -d '{
    "restaurant_id": 1,
    "start_time": "2025-10-30T19:00:00",
    "guest_count": 2
  }'
```




