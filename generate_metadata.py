#!/usr/bin/env python3
"""
Simple metadata generator - just abstract and keywords
"""
import asyncio
import json
import logging
import os
import re
import sys
from pathlib import Path

# Load environment
sys.path.append('app/backend')
try:
    from load_azd_env import load_azd_env  # type: ignore
    load_azd_env()
except ImportError:
    pass

from openai import AsyncAzureOpenAI

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def generate_metadata(pdf_path: str):
    """Generate abstract and keywords for a single PDF"""
    pdf_path = Path(pdf_path)
    json_path = pdf_path.with_suffix('.json')
    
    # Skip if already has abstract and keywords
    if json_path.exists():
        try:
            data = json.loads(json_path.read_text())
            if data.get('abstract') and data.get('keywords'):
                logger.info(f"Already has metadata: {pdf_path.name}")
                return
        except:
            pass
    
    # Extract text from PDF
    try:
        import pypdf
        with open(pdf_path, "rb") as f:
            reader = pypdf.PdfReader(f)
            text = "\n".join(page.extract_text() for page in reader.pages)
    except Exception as e:
        logger.error(f"Failed to extract text from {pdf_path}: {e}")
        return
    
    if not text.strip():
        logger.warning(f"No text in {pdf_path}")
        return
    
    # Generate with AI
    try:
        from azure.identity.aio import AzureDeveloperCliCredential
        
        # Use Azure AD authentication
        credential = AzureDeveloperCliCredential()
        
        async def get_token():
            token = await credential.get_token("https://cognitiveservices.azure.com/.default")
            return token.token
        
        client = AsyncAzureOpenAI(
            api_version=os.getenv("AZURE_OPENAI_API_VERSION", "2024-10-21"),
            azure_endpoint=f"https://{os.getenv('AZURE_OPENAI_SERVICE')}.openai.azure.com",
            azure_ad_token_provider=get_token
        )
        
        response = await client.chat.completions.create(
            model=os.getenv("AZURE_OPENAI_CHATGPT_DEPLOYMENT"),
            messages=[
                {"role": "system", "content": "Generate a 20-30 word abstract and 5 keywords for banking regulations."},
                {"role": "user", "content": f"Document: {pdf_path.name}\nContent: {text[:2000]}\n\nFormat: ABSTRACT: [text]\nKEYWORDS: [word1, word2, word3, word4, word5]"}
            ],
            max_tokens=150,
            temperature=0.3
        )
        
        # Parse response
        text_response = response.choices[0].message.content
        abstract = ""
        keywords = []
        
        for line in text_response.split('\n'):
            if line.startswith('ABSTRACT:'):
                abstract = line.replace('ABSTRACT:', '').strip()
            elif line.startswith('KEYWORDS:'):
                keywords = [k.strip() for k in line.replace('KEYWORDS:', '').split(',')]
        
        # Update JSON
        data = {}
        if json_path.exists():
            data = json.loads(json_path.read_text())
        
        data['abstract'] = abstract
        data['keywords'] = keywords[:5]  # Ensure max 5
        
        json_path.write_text(json.dumps(data, indent=2))
        logger.info(f"Updated: {pdf_path.name}")
        
    except Exception as e:
        logger.error(f"AI generation failed for {pdf_path}: {e}")

async def main():
    if len(sys.argv) != 2:
        print("Usage: python generate_metadata_simple.py <pdf_file_or_directory>")
        return
    
    path = Path(sys.argv[1])
    
    if path.is_file() and path.suffix.lower() == '.pdf':
        await generate_metadata(str(path))
    elif path.is_dir():
        pdf_files = list(path.glob("*.pdf"))
        for pdf_file in pdf_files:
            await generate_metadata(str(pdf_file))
    else:
        print("Invalid path")

if __name__ == "__main__":
    asyncio.run(main())
