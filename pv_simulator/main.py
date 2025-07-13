import asyncio
import os
import signal

from consumer import Consumer
from logging_config import get_logger
from simulator import PhotovoltaicSimulator

logger = get_logger()

RABBITMQ_URL = os.getenv("RABBITMQ_URL")
QUEUE_NAME = os.getenv("QUEUE_NAME")


async def main():
    shutdown_event = asyncio.Event()

    def handle_shutdown():
        logger.info("Shutting down")
        shutdown_event.set()

    for sig in (signal.SIGTERM, signal.SIGINT):
        signal.signal(sig, handle_shutdown)

    await Consumer(
        get_pv_value_kw=PhotovoltaicSimulator.get_pv_value_kw
    ).start(
        shutdown_event=shutdown_event,
        rabbitmq_url=RABBITMQ_URL,
        queue_name=QUEUE_NAME
    )


if __name__ == '__main__':
    asyncio.run(main())
