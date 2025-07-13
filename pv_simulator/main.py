import asyncio

import aio_pika

RABBITMQ_URL = "amqp://guest:guest@rabbitmq"
QUEUE_NAME = 'power_meter'


async def main():
    connection = await aio_pika.connect_robust(RABBITMQ_URL)
    channel = await connection.channel()
    queue = await channel.declare_queue(name=QUEUE_NAME)

    async with queue.iterator() as queue_iter:
        async for message in queue_iter:  # type: aio_pika.IncomingMessage
            async with message.process(requeue=True):
                print(f"Received: {message.body}", flush=True)


if __name__ == '__main__':
    asyncio.run(main())
