import os

import pika
import json
import time
import random
from datetime import datetime, timezone

RABBITMQ_HOST = os.getenv("RABBITMQ_HOST")
QUEUE_NAME = os.getenv("QUEUE_NAME")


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
        print(f"Sent: {message}", flush=True)
        time.sleep(2)


if __name__ == '__main__':
    main()
