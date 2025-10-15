#!/usr/bin/env python3
"""
Enhanced metadata generator - generates abstract and keywords for PDFs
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
    
    # Skip if already has AI-generated abstract and keywords
    if json_path.exists():
        try:
            data = json.loads(json_path.read_text())
            if data.get('abstract') and data.get('keywords') and not data.get('abstract').startswith('Banking regulation:'):
                logger.info(f"Already has AI-generated metadata: {pdf_path.name}")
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
    
    # Generate with AI (with fallback to basic metadata)
    try:
        from azure.identity.aio import AzureDeveloperCliCredential
        
        # Use Azure AD authentication
        credential = AzureDeveloperCliCredential()
        
        async def get_token():
            token = await credential.get_token("https://cognitiveservices.azure.com/.default")
            return token.token
        
        client = AsyncAzureOpenAI(
            api_version=os.getenv("AZURE_OPENAI_API_VERSION") or "2024-06-01",
            azure_endpoint=f"https://{os.getenv('AZURE_OPENAI_SERVICE')}.openai.azure.com",
            azure_ad_token_provider=get_token
        )
        
        response = await client.chat.completions.create(
            model=os.getenv("AZURE_OPENAI_CHATGPT_MODEL", "gpt-4.1-mini"),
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
        data['searchTitle'] = abstract  # Map abstract to searchTitle
        data['title'] = abstract  # Also update title with abstract
        
        json_path.write_text(json.dumps(data, indent=2))
        logger.info(f"Enhanced metadata for: {pdf_path.name}")
        logger.info(f"  Abstract: {abstract}")
        logger.info(f"  Keywords: {', '.join(keywords)}")
        
    except Exception as e:
        logger.error(f"AI generation failed for {pdf_path}: {e}")
        logger.error("Cannot generate metadata without Azure AI. Please check your Azure OpenAI configuration.")
        return

async def main():
    if len(sys.argv) != 2:
        print("Usage: python enhanced_metadata_generator.py <pdf_file_or_directory>")
        return
    
    path = Path(sys.argv[1])
    
    if path.is_file() and path.suffix.lower() == '.pdf':
        await generate_metadata(str(path))
    elif path.is_dir():
        pdf_files = list(path.glob("*.pdf"))
        logger.info(f"Found {len(pdf_files)} PDF files to process")
        for i, pdf_file in enumerate(pdf_files, 1):
            logger.info(f"Processing {i}/{len(pdf_files)}: {pdf_file.name}")
            await generate_metadata(str(pdf_file))
    else:
        print("Invalid path")

if __name__ == "__main__":
    asyncio.run(main())
