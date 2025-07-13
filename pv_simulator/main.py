import asyncio
import json
import logging
import os
import signal
from datetime import datetime, timezone

import aio_pika

from simulator import PhotovoltaicSimulator

os.makedirs("logs", exist_ok=True)
logger = logging.getLogger("pv_logger")
logger.setLevel(logging.INFO)
fh = logging.FileHandler("logs/pv_output.log")
fh.setLevel(logging.INFO)
formatter = logging.Formatter('%(asctime)s %(levelname)s %(message)s')
fh.setFormatter(formatter)
logger.addHandler(fh)
sh = logging.StreamHandler()
sh.setFormatter(formatter)
logger.addHandler(sh)
logger.propagate = False

RABBITMQ_URL = os.getenv("RABBITMQ_URL")
QUEUE_NAME = os.getenv("QUEUE_NAME")

shutdown_event = asyncio.Event()


def handle_shutdown():
    logger.info("Shutting down")
    shutdown_event.set()


async def main():
    connection = await aio_pika.connect_robust(RABBITMQ_URL)
    channel = await connection.channel()
    queue = await channel.declare_queue(name=QUEUE_NAME)

    async with queue.iterator() as queue_iter:
        async for message in queue_iter:  # type: aio_pika.IncomingMessage
            async with message.process(requeue=True):
                try:
                    event_data = json.loads(message.body.decode())
                    pv_kw = PhotovoltaicSimulator.get_pv_value_kw(
                        event_datetime=datetime.fromtimestamp(event_data["timestamp"])
                    )
                    consumption_kw = event_data["consumption_kw"]
                    log_entry = {
                        **event_data,
                        "pv_kw": pv_kw,
                        "net_kw": pv_kw - consumption_kw
                    }
                    logger.info(json.dumps(log_entry))
                except Exception as e:
                    import traceback
                    logger.error(json.dumps({
                        "level": "ERROR",
                        "event": "handle_message",
                        "error": f"{type(e).__name__}: {e}",
                        "trace": traceback.format_exc(),
                        "timestamp": datetime.now(timezone.utc).isoformat()
                    }))
            if shutdown_event.is_set():
                break


if __name__ == '__main__':
    loop = asyncio.get_event_loop()
    for sig in (signal.SIGINT, signal.SIGTERM):
        loop.add_signal_handler(sig, handle_shutdown)
    try:
        loop.run_until_complete(main())
    finally:
        loop.close()
