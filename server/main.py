import os
from datetime import datetime
from communications.server import Server
import logging
logger = logging.getLogger(__name__)

if __name__ == "__main__":
    path = str(os.getcwd()).replace("\dist", '')
    os.system(f"pip install -r {path}//requirements.txt")
    logging.basicConfig(filename=os.getcwd() + f"//server//logs//serverlog {datetime.now().date()} {datetime.now().hour}.log", level=logging.INFO)
    logger.info(f"[{datetime.now()}] Initializing Server...")
    s = Server(8734)