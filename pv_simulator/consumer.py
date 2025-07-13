import json
from dataclasses import dataclass
from datetime import datetime, timezone

import aio_pika

from logging_config import get_logger

logger = get_logger()


@dataclass
class Consumer:
    get_pv_value_kw: callable

    async def start(self, shutdown_event, rabbitmq_url: str, queue_name: str):
        connection = await aio_pika.connect_robust(rabbitmq_url)
        try:
            channel = await connection.channel()
            queue = await channel.declare_queue(name=queue_name)

            async with queue.iterator() as queue_iter:
                async for message in queue_iter:  # type: aio_pika.IncomingMessage
                    async with message.process(requeue=True):
                        self.process_message(message)
                    if shutdown_event.is_set():
                        break
        finally:
            await connection.close()
            logger.info("Connection closed")


    def process_message(self, message: aio_pika.IncomingMessage):
        try:
            event_data = json.loads(message.body.decode())
            pv_kw = self.get_pv_value_kw(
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
