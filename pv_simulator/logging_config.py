import logging
import os


def get_logger():
    os.makedirs("logs", exist_ok=True)
    logger = logging.getLogger("pv_logger")
    if logger.handlers:
        return logger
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
    return logger
