import logging
import os
import queue
from logging.handlers import QueueHandler, QueueListener

_loggers = {}
_listeners = {}


def get_logger(name: str, level=logging.INFO):
    if name in _loggers:
        return _loggers[name]

    os.makedirs("logs", exist_ok=True)

    logger = logging.getLogger(name)
    logger.setLevel(level)
    logger.propagate = False
    log_queue = queue.Queue()
    logger.addHandler(QueueHandler(log_queue))
    formatter = logging.Formatter('%(message)s')
    file_handler = logging.FileHandler(f"logs/{name}.log")
    file_handler.setLevel(level)
    file_handler.setFormatter(formatter)
    if name not in _listeners:
        listener = QueueListener(log_queue, file_handler)
        listener.start()
        _listeners[name] = listener

    _loggers[name] = logger
    return logger
