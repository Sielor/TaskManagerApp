import logging
import os
from datetime import datetime
from communications.server import app
import uvicorn


logger = logging.getLogger(__name__)

if __name__ == "__main__":
    logging.basicConfig(filename=os.getcwd() + f"//server//logs//log_{datetime.now().date()}_{datetime.now().hour}.log", level=logging.INFO)
    logger.info(f"[{datetime.now()}] Initializing Server...")
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
    