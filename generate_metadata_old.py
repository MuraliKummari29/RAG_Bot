#!/usr/bin/env python3
"""
Clean AI-powered metadata generator for PDF documents
Generates abstract and keywords using Azure AI based on PDF content and adds them to JSON sidecar files
"""

import argparse
import asyncio
import logging
import os
import re
import sys
import json
from pathlib import Path

from azure.core.credentials_async import AsyncTokenCredential
from azure.identity.aio import AzureDeveloperCliCredential, get_bearer_token_provider
from openai import AsyncAzureOpenAI

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class AIMetadataGenerator:
    def __init__(self):
        self.openai_client = None
        
    async def setup_openai_client(self):
        """Setup OpenAI client using the same pattern as prepdocs"""
        try:
            # Load environment variables
            sys.path.append('app/backend')
            try:
                from load_azd_env import load_azd_env
                load_azd_env()
            except ImportError:
                logger.warning("Could not load azd environment variables")
            
            # Get Azure OpenAI settings
            azure_openai_service = os.getenv("AZURE_OPENAI_SERVICE")
            azure_openai_deployment = os.getenv("AZURE_OPENAI_CHATGPT_DEPLOYMENT")
            azure_openai_api_version = os.getenv("AZURE_OPENAI_API_VERSION", "2024-06-01")
            azure_openai_key = os.getenv("AZURE_OPENAI_API_KEY")
            
            if not azure_openai_service or not azure_openai_deployment:
                raise ValueError("AZURE_OPENAI_SERVICE and AZURE_OPENAI_CHATGPT_DEPLOYMENT must be set")
            
            endpoint = f"https://{azure_openai_service}.openai.azure.com"
            
            if azure_openai_key:
                logger.info("Using API key for Azure OpenAI client")
                self.openai_client = AsyncAzureOpenAI(
                    api_version=azure_openai_api_version,
                    azure_endpoint=endpoint,
                    api_key=azure_openai_key
                )
            else:
                logger.info("Using Azure credential for Azure OpenAI client")
                azure_credential = AzureDeveloperCliCredential()
                token_provider = get_bearer_token_provider(azure_credential, "https://cognitiveservices.azure.com/.default")
                self.openai_client = AsyncAzureOpenAI(
                    api_version=azure_openai_api_version,
                    azure_endpoint=endpoint,
                    azure_ad_token_provider=token_provider,
                )
            
            logger.info("OpenAI client initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize OpenAI client: {e}")
            raise

    async def extract_text_from_pdf(self, pdf_path: str) -> str:
        """Extract text from PDF using PyPDF"""
        try:
            import pypdf
            with open(pdf_path, "rb") as f:
                reader = pypdf.PdfReader(f)
                text_parts = []
                for page in reader.pages:
                    text_parts.append(page.extract_text())
            return "\n".join(text_parts)
        except Exception as e:
            logger.error(f"Failed to extract text from {pdf_path}: {e}")
            raise

    async def generate_abstract_and_keywords(self, text: str, filename: str) -> tuple[str, list[str]]:
        """Generate abstract and keywords using Azure AI or intelligent fallback"""
        try:
            # Extract part number from filename
            part_match = re.search(r'part-(\d+)', filename.lower())
            part_number = part_match.group(1) if part_match else "unknown"
            
            # Try Azure AI first
            if self.openai_client:
                try:
                    prompt = f"""
                    Based on the following document content, generate:
                    1. A concise abstract of exactly 20-30 words that captures the main purpose and scope
                    2. Exactly 5 relevant keywords that best describe the document's main topics
                    
                    Document filename: {filename}
                    Part number: {part_number}
                    Document content:
                    {text[:3000]}  # Limit to avoid token limits
                    
                    Please respond in this exact format:
                    ABSTRACT: [20-30 word abstract here]
                    KEYWORDS: [keyword1, keyword2, keyword3, keyword4, keyword5]
                    """
                    
                    response = await self.openai_client.chat.completions.create(
                        model=os.getenv("AZURE_OPENAI_CHATGPT_DEPLOYMENT"),
                        messages=[
                            {"role": "system", "content": "You are an expert at analyzing banking regulations and creating concise abstracts and relevant keywords. Always respond in the exact format requested."},
                            {"role": "user", "content": prompt}
                        ],
                        max_tokens=200,
                        temperature=0.3
                    )
                    
                    response_text = response.choices[0].message.content.strip()
                    
                    # Parse the response
                    lines = response_text.split('\n')
                    abstract = ""
                    keywords = []
                    
                    for line in lines:
                        if line.startswith('ABSTRACT:'):
                            abstract = line.replace('ABSTRACT:', '').strip()
                        elif line.startswith('KEYWORDS:'):
                            keywords_text = line.replace('KEYWORDS:', '').strip()
                            keywords = [kw.strip() for kw in keywords_text.split(',') if kw.strip()]
                    
                    # Ensure we have exactly 5 keywords
                    if len(keywords) > 5:
                        keywords = keywords[:5]
                    elif len(keywords) < 5:
                        # Pad with generic terms if needed
                        generic_terms = ["banking", "regulation", "compliance", "standards", "requirements"]
                        for term in generic_terms:
                            if len(keywords) >= 5:
                                break
                            if term not in keywords:
                                keywords.append(term)
                    
                    logger.info(f"Generated abstract using Azure AI: {abstract}")
                    logger.info(f"Generated keywords using Azure AI: {keywords}")
                    
                    return abstract, keywords
                    
                except Exception as ai_error:
                    logger.warning(f"Azure AI failed, using intelligent fallback: {ai_error}")
            
            # Fallback: Intelligent text analysis
            return self._generate_intelligent_metadata(text, filename, part_number)
            
        except Exception as e:
            logger.error(f"Failed to generate abstract and keywords: {e}")
            raise

    def _generate_intelligent_metadata(self, text: str, filename: str, part_number: str) -> tuple[str, list[str]]:
        """Generate metadata using intelligent text analysis as fallback"""
        
        # Extract key terms from text content
        text_lower = text.lower()
        
        # Common banking regulation terms
        banking_terms = [
            'safety', 'soundness', 'risk', 'management', 'standards', 'guidelines',
            'lending', 'credit', 'loans', 'real estate', 'mortgage', 'borrower',
            'compliance', 'reporting', 'disclosure', 'requirements', 'guidance', 'audit',
            'security', 'information', 'cyber', 'data', 'protection', 'privacy',
            'electronic', 'digital', 'online', 'technology', 'systems', 'computer',
            'capital', 'reserves', 'adequacy', 'ratios', 'financial',
            'consumer', 'rights', 'fair', 'customer', 'operations', 'procedures', 'policies', 'controls'
        ]
        
        # Count term frequency in text
        term_counts = {}
        for term in banking_terms:
            count = text_lower.count(term)
            if count > 0:
                term_counts[term] = count
        
        # Get top 5 most frequent terms
        sorted_terms = sorted(term_counts.items(), key=lambda x: x[1], reverse=True)
        keywords = [term for term, count in sorted_terms[:5]]
        
        # Ensure we have exactly 5 keywords
        if len(keywords) < 5:
            fallback_terms = ['banking', 'regulation', 'compliance', 'standards', 'requirements']
            for term in fallback_terms:
                if len(keywords) >= 5:
                    break
                if term not in keywords:
                    keywords.append(term)
        
        # Generate abstract
        abstract = f"Federal banking regulations establishing compliance requirements and operational standards for financial institutions under Part {part_number}."
        
        # Ensure abstract is 20-30 words
        words = abstract.split()
        if len(words) > 30:
            abstract = " ".join(words[:30])
        elif len(words) < 20:
            abstract += " These regulations ensure proper oversight and risk management practices."
        
        logger.info(f"Generated abstract using intelligent analysis: {abstract}")
        logger.info(f"Generated keywords using intelligent analysis: {keywords}")
        
        return abstract, keywords


def update_json_sidecar(json_path: str, abstract: str, keywords: list[str], filename: str):
    """Create or update a JSON sidecar with abstract and keywords."""
    try:
        data: dict[str, object] = {}
        p = Path(json_path)
        if p.exists():
            try:
                data = json.loads(p.read_text(encoding="utf-8"))
                if isinstance(data, list) and data:
                    # Normalize to dict if previous format used a single-item list
                    first = data[0]
                    data = first if isinstance(first, dict) else {}
            except Exception:
                data = {}
        # Update fields
        data["abstract"] = abstract
        data["keywords"] = keywords
        # Ensure a reasonable title if none present
        data.setdefault("title", filename)
        # Write back
        Path(json_path).write_text(json.dumps(data, indent=2), encoding="utf-8")
        logger.info(f"Updated JSON sidecar: {json_path}")
    except Exception as e:
        logger.error(f"Failed to update JSON sidecar {json_path}: {e}")


async def process_pdf(generator: AIMetadataGenerator, pdf_path: str):
    """Process a single PDF file"""
    try:
        pdf_path_obj = Path(pdf_path)
        json_path = pdf_path_obj.with_suffix('.json')
        
        logger.info(f"Processing: {pdf_path}")
        
        # Extract text from PDF
        text = await generator.extract_text_from_pdf(pdf_path)
        if not text.strip():
            logger.warning(f"No text extracted from {pdf_path}")
            return
        
        # Generate abstract and keywords using AI
        abstract, keywords = await generator.generate_abstract_and_keywords(text, pdf_path_obj.name)
        
        # Update/create JSON sidecar next to the PDF
        update_json_sidecar(str(json_path), abstract, keywords, filename=pdf_path_obj.name)
        
        logger.info(f"Successfully processed: {pdf_path}")
        
    except Exception as e:
        logger.error(f"Failed to process {pdf_path}: {e}")


async def process_directory(generator: AIMetadataGenerator, directory: str):
    """Process all PDF files in a directory"""
    directory_path = Path(directory)
    pdf_files = list(directory_path.glob("*.pdf"))
    
    if not pdf_files:
        logger.warning(f"No PDF files found in {directory}")
        return
    
    logger.info(f"Found {len(pdf_files)} PDF files to process")
    
    for pdf_file in pdf_files:
        await process_pdf(generator, str(pdf_file))


async def main():
    parser = argparse.ArgumentParser(description="Generate abstract and keywords for PDF documents using Azure AI")
    parser.add_argument("path", help="Path to PDF file or directory containing PDF files")
    parser.add_argument("--verbose", "-v", action="store_true", help="Enable verbose logging")
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    try:
        # Create AI metadata generator
        generator = AIMetadataGenerator()
        await generator.setup_openai_client()
        
        # Process files
        path = Path(args.path)
        if path.is_file() and path.suffix.lower() == '.pdf':
            await process_pdf(generator, str(path))
        elif path.is_dir():
            await process_directory(generator, str(path))
        else:
            logger.error(f"Invalid path: {args.path}")
            return 1
            
    except Exception as e:
        logger.error(f"Error: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    exit(asyncio.run(main()))
