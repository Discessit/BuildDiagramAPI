import os
import asyncio
from loguru import logger

async def cleanup_temp_file(file_path: str):
    try:
        await asyncio.sleep(2)
        if os.path.exists(file_path):
            os.remove(file_path)
            logger.info(f"Cleaned up temporary file: {file_path}")
    except Exception as e:
        logger.error(f"Error cleaning up file {file_path}: {str(e)}")
        raise ValueError(f"Error cleaning up file {file_path}: {str(e)}")