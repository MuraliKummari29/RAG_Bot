#!/usr/bin/env python3
"""
Enhanced metadata generator - adds abstract and keywords to existing metadata files
Maps abstract to searchTitle field as requested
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

async def generate_enhanced_metadata(pdf_path: str):
    """Generate abstract and keywords for a single PDF and update metadata"""
    pdf_path = Path(pdf_path)
    json_path = pdf_path.with_suffix('.json')
    
    # Load existing metadata
    if not json_path.exists():
        logger.warning(f"No metadata file found for {pdf_path.name}")
        return
    
    try:
        data = json.loads(json_path.read_text())
    except Exception as e:
        logger.error(f"Failed to load metadata for {pdf_path.name}: {e}")
        return
    
    # Skip if already has abstract and keywords
    if data.get('abstract') and data.get('keyWords'):
        logger.info(f"Already has enhanced metadata: {pdf_path.name}")
        return
    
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
        
        # Create a more detailed prompt for banking regulations
        document_name = data.get('document_name', pdf_path.name)
        cfr_reference = data.get('cfr_reference', '')
        
        prompt = f"""Generate a comprehensive abstract and keywords for this banking/financial regulation document.

Document: {document_name}
CFR Reference: {cfr_reference}
Content Preview: {text[:3000]}

Please provide:
1. ABSTRACT: A 2-3 sentence summary (20-30 words) explaining what this regulation covers and its main purpose
2. KEYWORDS: 5-7 relevant keywords that would help users find this document

Format your response as:
ABSTRACT: [your abstract here]
KEYWORDS: [keyword1, keyword2, keyword3, keyword4, keyword5]"""

        response = await client.chat.completions.create(
            model=os.getenv("AZURE_OPENAI_CHATGPT_DEPLOYMENT"),
            messages=[
                {"role": "system", "content": "You are an expert in banking and financial regulations. Generate clear, concise abstracts and relevant keywords for regulatory documents."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=200,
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
        
        # Update metadata with enhanced fields
        data['abstract'] = abstract
        data['keyWords'] = keywords[:7]  # Ensure max 7 keywords
        
        # Map abstract to searchTitle as requested
        if abstract:
            data['searchTitle'] = abstract
        
        # Add other useful fields for search
        data['content'] = text[:1000]  # First 1000 chars for preview
        data['fileName'] = pdf_path.name
        data['sourcefile'] = str(pdf_path)
        data['sourcepage'] = "1"  # Default page
        data['pubDate'] = data.get('dateIssued', data.get('effective_date', ''))
        data['docAuthor'] = data.get('author_org', data.get('author', ''))
        
        # Write updated metadata
        json_path.write_text(json.dumps(data, indent=2))
        logger.info(f"Enhanced metadata for: {pdf_path.name}")
        logger.info(f"  Abstract: {abstract[:50]}...")
        logger.info(f"  Keywords: {', '.join(keywords[:3])}...")
        
    except Exception as e:
        logger.error(f"AI generation failed for {pdf_path}: {e}")

async def main():
    if len(sys.argv) != 2:
        print("Usage: python enhanced_metadata_generator.py <pdf_file_or_directory>")
        return
    
    path = Path(sys.argv[1])
    
    if path.is_file() and path.suffix.lower() == '.pdf':
        await generate_enhanced_metadata(str(path))
    elif path.is_dir():
        pdf_files = list(path.glob("*.pdf"))
        logger.info(f"Found {len(pdf_files)} PDF files to process")
        
        for i, pdf_file in enumerate(pdf_files, 1):
            logger.info(f"Processing {i}/{len(pdf_files)}: {pdf_file.name}")
            await generate_enhanced_metadata(str(pdf_file))
            
            # Small delay to avoid rate limiting
            await asyncio.sleep(1)
    else:
        print("Invalid path")

if __name__ == "__main__":
    asyncio.run(main())
