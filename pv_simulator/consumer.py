import json
from dataclasses import dataclass
from datetime import datetime, timezone

import aio_pika

from logging_config import get_logger

service_logger = get_logger("service", to_stdout=True)
event_logger = get_logger("event")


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
            now = datetime.now(timezone.utc)
            service_logger.info(
                json.dumps({
                    "message": "Connection closed",
                    "timestamp": now.isoformat(),
                    "timestamp_unix": int(now.timestamp() * 1000)
                })
            )

    def process_message(self, message: aio_pika.IncomingMessage):
        try:
            event_data = json.loads(message.body.decode())
            event_datetime = datetime.fromtimestamp(event_data["timestamp_unix"] / 1000, tz=timezone.utc)
            pv_kw = self.get_pv_value_kw(event_datetime=event_datetime)
            log_entry = {
                **event_data,
                "pv_kw": pv_kw,
                "net_kw": pv_kw - event_data["consumption_kw"]
            }
            event_logger.info(json.dumps(log_entry))
        except Exception as e:
            import traceback
            service_logger.error(json.dumps({
                "level": "ERROR",
                "event": "handle_message",
                "error": f"{type(e).__name__}: {e}",
                "trace": traceback.format_exc(),
                "timestamp": datetime.now(timezone.utc).isoformat()
            }))
