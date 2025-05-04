from model.classifier import Classifier
import logging
import os
from datetime import datetime
logger = logging.getLogger(__name__)

if __name__ == "__main__":
    logging.basicConfig(filename=os.getcwd() + f"//server//logs//serverlog {datetime.now().date()} {datetime.now().hour}.log", level=logging.INFO)
    logger.info(f"[{datetime.now()}] Initializing Server...")
    c = Classifier(True)