#!/usr/bin/env python3
"""
Container-friendly pipeline for data processing
This version works in Azure Container Apps environment
"""
import os
import sys
import logging
from pathlib import Path

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def check_environment():
    """Check if required environment variables are set"""
    required_vars = ['AZURE_CLIENT_ID']
    missing_vars = []
    
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        logger.error(f"Missing required environment variables: {missing_vars}")
        return False
    
    logger.info("✅ All required environment variables are set")
    return True

def check_data_directory():
    """Check if data directory exists and is accessible"""
    data_dir = Path("/app/data")
    
    if not data_dir.exists():
        logger.warning(f"Data directory does not exist: {data_dir}")
        # Create the directory
        try:
            data_dir.mkdir(parents=True, exist_ok=True)
            logger.info(f"✅ Created data directory: {data_dir}")
        except Exception as e:
            logger.error(f"Failed to create data directory: {e}")
            return False
    else:
        logger.info(f"✅ Data directory exists: {data_dir}")
    
    # Check if directory is writable
    try:
        test_file = data_dir / "test_write.tmp"
        test_file.write_text("test")
        test_file.unlink()
        logger.info("✅ Data directory is writable")
    except Exception as e:
        logger.error(f"Data directory is not writable: {e}")
        return False
    
    return True

def create_sample_data():
    """Create sample data for testing"""
    data_dir = Path("/app/data")
    
    # Create a sample CSV file
    sample_csv = data_dir / "sample_data.csv"
    sample_content = """title,description,date
Sample Document 1,This is a sample document for testing,2025-10-13
Sample Document 2,Another sample document,2025-10-13
Sample Document 3,Third sample document,2025-10-13"""
    
    try:
        sample_csv.write_text(sample_content)
        logger.info(f"✅ Created sample data file: {sample_csv}")
        return True
    except Exception as e:
        logger.error(f"Failed to create sample data: {e}")
        return False

def process_data():
    """Process the data (placeholder for actual processing logic)"""
    data_dir = Path("/app/data")
    
    logger.info("🔄 Starting data processing...")
    
    # List files in data directory
    files = list(data_dir.glob("*"))
    logger.info(f"Found {len(files)} files in data directory:")
    for file in files:
        logger.info(f"  - {file.name}")
    
    # Create a processed data file
    processed_file = data_dir / "processed_data.json"
    processed_content = """{
    "status": "processed",
    "timestamp": "2025-10-13T05:00:00Z",
    "files_processed": """ + str(len(files)) + """,
    "message": "Data processing completed successfully"
}"""
    
    try:
        processed_file.write_text(processed_content)
        logger.info(f"✅ Created processed data file: {processed_file}")
        return True
    except Exception as e:
        logger.error(f"Failed to create processed data: {e}")
        return False

def main():
    """Main pipeline function"""
    logger.info("🚀 Starting Container Pipeline")
    
    # Step 1: Check environment
    if not check_environment():
        logger.error("❌ Environment check failed")
        sys.exit(1)
    
    # Step 2: Check data directory
    if not check_data_directory():
        logger.error("❌ Data directory check failed")
        sys.exit(1)
    
    # Step 3: Create sample data (for testing)
    if not create_sample_data():
        logger.error("❌ Sample data creation failed")
        sys.exit(1)
    
    # Step 4: Process data
    if not process_data():
        logger.error("❌ Data processing failed")
        sys.exit(1)
    
    logger.info("🎉 Pipeline completed successfully!")
    logger.info("✅ Data processing pipeline finished")

if __name__ == "__main__":
    main()
