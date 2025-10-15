#!/usr/bin/env python3
"""
Complete Data Ingestion Pipeline
Runs eCFR PDF generation followed by enhanced metadata generation
"""
import asyncio
import json
import logging
import os
import subprocess
import sys
from pathlib import Path
from typing import List, Optional

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class DataIngestionPipeline:
    def __init__(self, csv_file: str, output_dir: str = "./data"):
        self.csv_file = Path(csv_file)
        self.output_dir = Path(output_dir)
        self.project_root = Path(__file__).parent
        
        # Validate inputs
        if not self.csv_file.exists():
            raise FileNotFoundError(f"CSV file not found: {csv_file}")
        
        # Ensure output directory exists
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Pipeline initialized:")
        logger.info(f"  CSV file: {self.csv_file}")
        logger.info(f"  Output directory: {self.output_dir}")
        logger.info(f"  Project root: {self.project_root}")

    def run_ecfr_batch_pdf(self) -> bool:
        """Run the eCFR batch PDF generation"""
        logger.info("=" * 60)
        logger.info("STEP 1: Running eCFR Batch PDF Generation")
        logger.info("=" * 60)
        
        try:
            # Build command for eCFR batch PDF generation
            cmd = [
                sys.executable,
                str(self.project_root / "eCFR" / "ecfr_batch_pdf.py"),
                "--infile", str(self.csv_file),
                "--outdir", str(self.output_dir),
                "--write-metadata",
                "--verbose"
            ]
            
            logger.info(f"Running command: {' '.join(cmd)}")
            
            # Run the command
            result = subprocess.run(
                cmd,
                cwd=self.project_root,
                capture_output=True,
                text=True,
                timeout=3600  # 1 hour timeout
            )
            
            if result.returncode == 0:
                logger.info("✅ eCFR PDF generation completed successfully")
                logger.info("Output:")
                logger.info(result.stdout)
                return True
            else:
                logger.error("❌ eCFR PDF generation failed")
                logger.error("Error output:")
                logger.error(result.stderr)
                return False
                
        except subprocess.TimeoutExpired:
            logger.error("❌ eCFR PDF generation timed out after 1 hour")
            return False
        except Exception as e:
            logger.error(f"❌ Error running eCFR PDF generation: {e}")
            return False

    async def run_enhanced_metadata_generator(self) -> bool:
        """Run the enhanced metadata generator"""
        logger.info("=" * 60)
        logger.info("STEP 2: Running Enhanced Metadata Generator")
        logger.info("=" * 60)
        
        try:
            # Build command for enhanced metadata generation
            cmd = [
                sys.executable,
                str(self.project_root / "enhanced_metadata_generator.py"),
                str(self.output_dir)
            ]
            
            logger.info(f"Running command: {' '.join(cmd)}")
            
            # Run the command
            process = await asyncio.create_subprocess_exec(
                *cmd,
                cwd=self.project_root,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            stdout, stderr = await asyncio.wait_for(process.communicate(), timeout=1800)  # 30 min timeout
            
            if process.returncode == 0:
                logger.info("✅ Enhanced metadata generation completed successfully")
                logger.info("Output:")
                logger.info(stdout.decode())
                return True
            else:
                logger.error("❌ Enhanced metadata generation failed")
                logger.error("Error output:")
                logger.error(stderr.decode())
                return False
                
        except asyncio.TimeoutError:
            logger.error("❌ Enhanced metadata generation timed out after 30 minutes")
            return False
        except Exception as e:
            logger.error(f"❌ Error running enhanced metadata generation: {e}")
            return False


    def get_pipeline_summary(self) -> dict:
        """Get summary of the pipeline results"""
        pdf_files = list(self.output_dir.glob("*.pdf"))
        json_files = list(self.output_dir.glob("*.json"))
        
        # Count files with enhanced metadata
        enhanced_count = 0
        for json_file in json_files:
            try:
                with open(json_file, 'r') as f:
                    data = json.load(f)
                    if data.get('abstract') and data.get('keyWords'):
                        enhanced_count += 1
            except:
                pass
        
        return {
            "total_pdfs": len(pdf_files),
            "total_metadata_files": len(json_files),
            "enhanced_metadata_files": enhanced_count,
            "output_directory": str(self.output_dir)
        }

    def cleanup_md5_files(self) -> None:
        """Remove MD5 files to force re-processing"""
        logger.info("=" * 60)
        logger.info("STEP 3: Cleaning up MD5 files")
        logger.info("=" * 60)
        
        md5_files = list(self.output_dir.glob("*.md5"))
        if md5_files:
            for md5_file in md5_files:
                md5_file.unlink()
                logger.info(f"Removed: {md5_file.name}")
            logger.info(f"✅ Removed {len(md5_files)} MD5 files")
        else:
            logger.info("No MD5 files found to remove")

    def enable_acls(self) -> bool:
        """Enable ACLs in the search index"""
        logger.info("=" * 60)
        logger.info("STEP 4: Enabling ACLs in Search Index")
        logger.info("=" * 60)
        
        try:
            cmd = [
                sys.executable,
                str(self.project_root / "scripts" / "manageacl.py"),
                "--acl-action", "enable_acls",
                "--verbose"
            ]
            
            logger.info(f"Running command: {' '.join(cmd)}")
            
            result = subprocess.run(
                cmd,
                cwd=self.project_root,
                capture_output=True,
                text=True,
                timeout=300  # 5 minute timeout
            )
            
            if result.returncode == 0:
                logger.info("✅ ACLs enabled successfully")
                logger.info("Output:")
                logger.info(result.stdout)
                return True
            else:
                logger.error("❌ Failed to enable ACLs")
                logger.error("Error output:")
                logger.error(result.stderr)
                return False
                
        except subprocess.TimeoutExpired:
            logger.error("❌ ACL enablement timed out")
            return False
        except Exception as e:
            logger.error(f"❌ Error enabling ACLs: {e}")
            return False

    def run_data_ingestion(self) -> bool:
        """Run the final data ingestion"""
        logger.info("=" * 60)
        logger.info("STEP 5: Running Data Ingestion")
        logger.info("=" * 60)
        
        try:
            # Set environment variable for search index
            env = os.environ.copy()
            env['AZURE_SEARCH_INDEX'] = 'gptkbindex-wm-v2'
            
            cmd = [
                str(self.project_root / "scripts" / "prepdocs.sh"),
                "--removeall",
                "--verbose"
            ]
            
            logger.info(f"Running command: {' '.join(cmd)}")
            logger.info(f"Environment: AZURE_SEARCH_INDEX={env.get('AZURE_SEARCH_INDEX')}")
            
            result = subprocess.run(
                cmd,
                cwd=self.project_root,
                env=env,
                capture_output=True,
                text=True,
                timeout=3600  # 1 hour timeout
            )
            
            if result.returncode == 0:
                logger.info("✅ Data ingestion completed successfully")
                logger.info("Output:")
                logger.info(result.stdout)
                return True
            else:
                logger.error("❌ Data ingestion failed")
                logger.error("Error output:")
                logger.error(result.stderr)
                return False
                
        except subprocess.TimeoutExpired:
            logger.error("❌ Data ingestion timed out after 1 hour")
            return False
        except Exception as e:
            logger.error(f"❌ Error running data ingestion: {e}")
            return False

    async def run_full_pipeline(self) -> bool:
        """Run the complete data ingestion pipeline"""
        logger.info("🚀 Starting Complete Data Ingestion Pipeline")
        logger.info("=" * 80)
        
        success = True
        
        # Step 1: Generate PDFs and initial metadata
        if not self.run_ecfr_batch_pdf():
            logger.error("Pipeline failed at PDF generation step")
            return False
        
        # Step 2: Generate enhanced metadata (abstracts and keywords)
        if not await self.run_enhanced_metadata_generator():
            logger.error("Pipeline failed at enhanced metadata generation step")
            return False
        
        # Step 3: Clean up MD5 files
        self.cleanup_md5_files()
        
        # Step 4: Enable ACLs
        if not self.enable_acls():
            logger.warning("ACL enablement failed, but continuing with pipeline")
        
        # Step 5: Run data ingestion
        if not self.run_data_ingestion():
            logger.error("Pipeline failed at data ingestion step")
            return False
        
        # Final summary
        logger.info("=" * 80)
        logger.info("🎉 PIPELINE COMPLETED SUCCESSFULLY!")
        logger.info("=" * 80)
        
        summary = self.get_pipeline_summary()
        logger.info("Pipeline Summary:")
        logger.info(f"  📄 Total PDFs generated: {summary['total_pdfs']}")
        logger.info(f"  📋 Total metadata files: {summary['total_metadata_files']}")
        logger.info(f"  ✨ Enhanced metadata files: {summary['enhanced_metadata_files']}")
        logger.info(f"  📁 Output directory: {summary['output_directory']}")
        
        return True

def main():
    """Main entry point"""
    if len(sys.argv) < 2:
        print("Usage: python run_data_ingestion_pipeline.py <csv_file> [output_directory]")
        print("\nAvailable CSV files:")
        csv_files = [
            "eCFR/Federal.csv",
            "eCFR/Federal_Part1.csv", 
            "eCFR/federal/Federal_part2.csv",
            "eCFR/federal/Federal_part3.csv",
            "eCFR/federal/Federal_part4.csv",
            "eCFR/federal/Federal_part5.csv"
        ]
        for csv in csv_files:
            if Path(csv).exists():
                print(f"  ✅ {csv}")
            else:
                print(f"  ❌ {csv} (not found)")
        sys.exit(1)
    
    csv_file = sys.argv[1]
    output_dir = sys.argv[2] if len(sys.argv) > 2 else "./data"
    
    try:
        pipeline = DataIngestionPipeline(csv_file, output_dir)
        success = asyncio.run(pipeline.run_full_pipeline())
        
        if success:
            print("\n🎉 Data ingestion pipeline completed successfully!")
            sys.exit(0)
        else:
            print("\n❌ Data ingestion pipeline failed!")
            sys.exit(1)
            
    except Exception as e:
        logger.error(f"Pipeline failed with error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
