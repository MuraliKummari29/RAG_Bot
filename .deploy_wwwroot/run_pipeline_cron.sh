#!/bin/bash

# Cron job wrapper for run_pipeline.py
# This script sets up the environment and runs the pipeline

# Set the working directory to the script location
cd /Users/muralikummari/Desktop/Sample

# Activate the virtual environment
source .venv/bin/activate

# Set environment variables (if needed)
export PYTHONPATH="/Users/muralikummari/Desktop/Sample:$PYTHONPATH"

# Create log directory if it doesn't exist
mkdir -p logs

# Run the pipeline and log output
echo "$(date): Starting pipeline execution" >> logs/pipeline_cron.log
python run_pipeline.py >> logs/pipeline_cron.log 2>&1
echo "$(date): Pipeline execution completed" >> logs/pipeline_cron.log
echo "----------------------------------------" >> logs/pipeline_cron.log

