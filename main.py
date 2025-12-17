"""Main entry point for the AI Autonomous Procurement Platform"""

import uvicorn
from loguru import logger
import sys

from src.api.app import create_app

# Configure logging
logger.remove()
logger.add(
    sys.stdout,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>",
    level="INFO",
)


def main():
    """Main entry point"""
    logger.info("Starting AI Autonomous Procurement Platform")

    app = create_app()

    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info",
    )


if __name__ == "__main__":
    main()
