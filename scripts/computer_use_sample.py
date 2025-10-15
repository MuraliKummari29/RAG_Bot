#!/usr/bin/env python3
"""
Computer Use sample script for Azure OpenAI
"""
import argparse
import asyncio
import json
import logging
import os
import sys
from pathlib import Path

# Add the current directory to the path so we can import from prepdocslib
sys.path.append(str(Path(__file__).parent.parent / "app" / "backend"))

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def main():
    parser = argparse.ArgumentParser(description="Computer Use sample for Azure OpenAI")
    parser.add_argument("--task", help="Task to perform")
    parser.add_argument("--verbose", action="store_true", help="Verbose output")
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # Load environment variables
    try:
        from load_azd_env import load_azd_env
        load_azd_env()
    except ImportError:
        pass
    
    try:
        if args.task:
            logger.info(f"Performing task: {args.task}")
            # Implementation for Computer Use sample
        else:
            logger.info("Please specify a --task")
        
    except Exception as e:
        logger.error(f"Error during task execution: {e}")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())
