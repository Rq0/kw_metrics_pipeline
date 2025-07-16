import asyncio
import json
import os
import signal
from datetime import datetime, timezone

from consumer import Consumer
from logging_config import get_logger
from simulator import PhotovoltaicSimulator

service_logger = get_logger("service", to_stdout=True)

RABBITMQ_URL = os.getenv("RABBITMQ_URL")
QUEUE_NAME = os.getenv("QUEUE_NAME")


async def main():
    shutdown_event = asyncio.Event()

    def handle_shutdown(*args):
        service_logger.info(json.dumps({
            "message": "Shutting down",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "timestamp_unix": int(datetime.now(timezone.utc).timestamp() * 1000),
        }))
        shutdown_event.set()

    for sig in (signal.SIGTERM, signal.SIGINT):
        signal.signal(sig, handle_shutdown)

    service_logger.info({
        "message": "Service started",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "timestamp_unix": int(datetime.now(timezone.utc).timestamp() * 1000),
    })
    await Consumer(
        get_pv_value_kw=PhotovoltaicSimulator.get_pv_value_kw
    ).start(
        shutdown_event=shutdown_event,
        rabbitmq_url=RABBITMQ_URL,
        queue_name=QUEUE_NAME
    )


if __name__ == '__main__':
    asyncio.run(main())
