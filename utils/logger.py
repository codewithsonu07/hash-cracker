import logging
from pathlib import Path

def setup_logger():
    Path("logs").mkdir(exist_ok=True)

    logging.basicConfig(
        filename="logs/activity.log",
        level=logging.INFO,
        format="%(asctime)s - %(message)s"
    )

    return logging.getLogger()
