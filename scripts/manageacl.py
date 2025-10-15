#!/usr/bin/env python3
"""
Manage Access Control Lists (ACLs) for documents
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

from prepdocslib.blobmanager import BlobManager
from prepdocslib.searchmanager import SearchManager

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def main():
    parser = argparse.ArgumentParser(description="Manage document access control lists")
    parser.add_argument("--add", help="Add ACL for a document")
    parser.add_argument("--remove", help="Remove ACL for a document")
    parser.add_argument("--list", help="List ACLs for a document")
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
    
    # Initialize managers with proper configuration
    from prepdocslib.strategy import SearchInfo
    from azure.identity.aio import AzureDeveloperCliCredential
    from azure.core.credentials import AzureKeyCredential
    
    # Get Azure credentials
    azd_credential = AzureDeveloperCliCredential()
    
    # Create search info
    search_info = SearchInfo(
        endpoint=f"https://{os.environ['AZURE_SEARCH_SERVICE']}.search.windows.net/",
        credential=azd_credential,
        index_name=os.environ['AZURE_SEARCH_INDEX']
    )
    
    # Initialize managers
    search_manager = SearchManager(search_info)
    blob_manager = BlobManager(
        endpoint=f"https://{os.environ['AZURE_STORAGE_ACCOUNT']}.blob.core.windows.net",
        container=os.environ['AZURE_STORAGE_CONTAINER'],
        account=os.environ['AZURE_STORAGE_ACCOUNT'],
        credential=azd_credential,
        resource_group=os.environ['AZURE_STORAGE_RESOURCE_GROUP'],
        subscription_id=os.environ['AZURE_SUBSCRIPTION_ID']
    )
    
    try:
        if args.add:
            logger.info(f"Adding ACL for document: {args.add}")
            # Implementation for adding ACL
        elif args.remove:
            logger.info(f"Removing ACL for document: {args.remove}")
            # Implementation for removing ACL
        elif args.list:
            logger.info(f"Listing ACLs for document: {args.list}")
            # Implementation for listing ACLs
        else:
            logger.info("No action specified. Use --add, --remove, or --list")
        
    except Exception as e:
        logger.error(f"Error managing ACLs: {e}")
        sys.exit(1)
    finally:
        # Clean up resources
        try:
            if hasattr(blob_manager, 'close_clients'):
                await blob_manager.close_clients()
            await azd_credential.close()
        except Exception as e:
            logger.debug(f"Failed to close resources cleanly: {e}")

if __name__ == "__main__":
    asyncio.run(main())
