import logging
import os

import pika
import json
import time
import random
from datetime import datetime, timezone

RABBITMQ_HOST = os.getenv("RABBITMQ_HOST")
QUEUE_NAME = os.getenv("QUEUE_NAME")

logger = logging.getLogger()
logger.setLevel(logging.INFO)
handler = logging.StreamHandler()
handler.setFormatter(logging.Formatter('%(message)s'))
logger.addHandler(handler)
logger.propagate = False


def main():
    connection = pika.BlockingConnection(
        pika.ConnectionParameters(host=RABBITMQ_HOST)
    )
    channel = connection.channel()
    channel.queue_declare(queue=QUEUE_NAME)

    while True:
        consumption = round(random.uniform(0.0, 10.0), 2)
        event_time = datetime.now(timezone.utc)
        message = {
            "timestamp": event_time.isoformat(),
            "timestamp_unix": int(event_time.timestamp() * 1000),
            "consumption_kw": consumption
        }
        channel.basic_publish(
            exchange='',
            routing_key=QUEUE_NAME,
            body=json.dumps(message)
        )
        logger.info(f"Sent: {message}")
        time.sleep(2)


if __name__ == '__main__':
    main()
