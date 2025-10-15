#!/usr/bin/env python3
"""
Simple pipeline to run eCFR PDF generation and enhanced metadata generation
"""
import asyncio
import subprocess
import sys
from pathlib import Path

def run_command(cmd, description):
    """Run a command and return success status"""
    print(f"\n{'='*50}")
    print(f"Running: {description}")
    print(f"Command: {' '.join(cmd)}")
    print(f"{'='*50}")
    
    try:
        result = subprocess.run(cmd, cwd=Path(__file__).parent, check=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed with exit code {e.returncode}")
        return False
    except Exception as e:
        print(f"❌ Error running {description}: {e}")
        return False

async def run_enhanced_metadata():
    """Run the enhanced metadata generator"""
    print(f"\n{'='*50}")
    print("Running: Enhanced Metadata Generation")
    print("Command: python enhanced_metadata_generator.py ../../data")
    print(f"{'='*50}")
    
    try:
        process = await asyncio.create_subprocess_exec(
            sys.executable, "enhanced_metadata_generator.py", "../../data",
            cwd=Path(__file__).parent
        )
        await process.communicate()
        
        if process.returncode == 0:
            print("✅ Enhanced metadata generation completed successfully")
            return True
        else:
            print(f"❌ Enhanced metadata generation failed with exit code {process.returncode}")
            return False
    except Exception as e:
        print(f"❌ Error running enhanced metadata generation: {e}")
        return False

async def main():
    csv_file = "eCFR/Federal.csv"
    
    # Check if the CSV file exists
    if not Path(csv_file).exists():
        print(f"❌ CSV file not found: {csv_file}")
        sys.exit(1)
    
    print("🚀 Starting PDF and Metadata Generation Pipeline")
    
    # Step 1: Generate PDFs
    cmd1 = [
        sys.executable, "eCFR/ecfr_batch_pdf.py",
        "--infile", csv_file,
        "--outdir", "../../data",
        "--write-metadata",
        "--verbose"
    ]
    
    if not run_command(cmd1, "eCFR PDF Generation"):
        print("❌ Pipeline failed at PDF generation step")
        sys.exit(1)
    
    # Step 2: Generate enhanced metadata
    if not await run_enhanced_metadata():
        print("❌ Pipeline failed at enhanced metadata generation step")
        sys.exit(1)
    
    print("\n🎉 Pipeline completed successfully!")
    print("Generated PDFs with enhanced metadata (abstracts and keywords)")

if __name__ == "__main__":
    asyncio.run(main())
