from loguru import logger
import sys

logger.remove() 
logger.add(sys.stderr, level="DEBUG") 
logger.add("logs/app.log", rotation="1 MB", level="DEBUG") 