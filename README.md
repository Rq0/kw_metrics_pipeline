# PV Simulator Challenge

This project simulates photovoltaic (PV) energy production and household consumption using a microservice architecture with RabbitMQ, Docker, structured logging, and Grafana dashboards.

## Description

The system consists of the following components:

- **Meter**: Generates random household consumption values (0.0–10.0 kW) every 2 seconds and publishes them to RabbitMQ.
- **PV Simulator**: Listens for consumption messages, calculates PV power production based on timestamp, subtracts consumption from production, and logs the result.
- **RabbitMQ**: Acts as the message broker between services.
- **Grafana + Loki + Promtail**: Used for log collection, monitoring, and visualization.
- **Logs**: All data is logged to disk as JSON with timestamp, consumption, PV power, and net power.

## Getting Started

### Requirements

- Docker
- Docker Compose

### Run the System

```bash
docker compose up -d --build
```

Services will start in the background:

- `meter` publishes simulated power consumption to RabbitMQ.
- `pv_simulator` consumes messages, calculates PV output, and writes structured logs.
- Logs are saved to `./logs/` and picked up by Promtail for visualization in Grafana.

## Dashboard

Grafana is accessible at:  
http://localhost:3000  
Default credentials: `admin` / `admin`

A preconfigured Grafana dashboard.
[link](http://localhost:3000/d/cd7ceab0-a38f-4ae1-8a86-6261e4be52dc/kw-dashboard?orgId=1&from=2025-07-14T03:41:13.000Z&to=2025-07-14T22:26:35.000Z&timezone=utc)

It displays:

- PV power production
- Average Household consumption
- Logs example
- Net power (PV - consumption)
 
Screenshot: ![dashboard.png](dashboard.png)

Example log entry:

```json
{
  "timestamp": "2025-07-13T10:08:46.648359+00:00",
  "timestamp_unix": 1752401326648,
  "consumption_kw": 7.5,
  "pv_kw": 1.854,
  "net_kw": -5.646
}
```

Logs are stored in the `./logs/` directory and are also viewable in Grafana via Loki.

## Reset State

To fully reset the environment (including logs and Grafana state):

```bash
docker compose down --volumes --remove-orphans && rm -r ./grafana-data ./logs
```

## Testing

To run unit tests:

```bash
pytest
```

Covered:

- PV generation logic
- Message processing
- Edge case handling
