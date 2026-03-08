import os
import requests
import time
from typing import List, Tuple
from utils.logger import setup_logger

logger = setup_logger("download_pdfs")

# Ensure directories exist
DOCS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "docs")
os.makedirs(DOCS_DIR, exist_ok=True)

# 15+ PDFs
PDF_SOURCES: List[Tuple[str, str]] = [
    ("https://arxiv.org/pdf/2005.11401.pdf", "rag_retrieval_augmented.pdf"),
    ("https://arxiv.org/pdf/2210.03629.pdf", "react_synergizing_reasoning_acting.pdf"),
    ("https://peerj.com/preprints/3190.pdf", "prophet_forecasting_scale.pdf"),
    ("https://arxiv.org/pdf/2308.11432.pdf", "graph_of_thoughts.pdf"),
    ("https://arxiv.org/pdf/2104.08709.pdf", "generative_agents.pdf"),
    ("https://arxiv.org/pdf/2107.14258.pdf", "arima_timeseries_analysis.pdf"),
    ("https://arxiv.org/pdf/2008.08622.pdf", "bert_language_understanding.pdf"),
    ("https://arxiv.org/pdf/1706.03762.pdf", "attention_is_all_you_need.pdf"),
    ("https://arxiv.org/pdf/2303.08774.pdf", "gpt4_technical_report.pdf"),
    ("https://arxiv.org/pdf/2302.13971.pdf", "llama_open_foundation.pdf"),
    ("https://arxiv.org/pdf/2310.06825.pdf", "mistral_7b.pdf"),
    ("https://arxiv.org/pdf/2203.02155.pdf", "instructgpt.pdf"),
    ("https://arxiv.org/pdf/2106.09685.pdf", "lora_low_rank.pdf"),
    ("https://arxiv.org/pdf/2305.14314.pdf", "qlora_efficient_finetuning.pdf"),
    ("https://arxiv.org/pdf/2401.03428.pdf", "mixtral_8x7b.pdf"),
    ("https://arxiv.org/pdf/2312.11805.pdf", "gemini_technical_report.pdf"),
]

def is_valid_pdf(filepath: str) -> bool:
    """Check magic bytes to validate PDF format."""
    try:
        with open(filepath, 'rb') as f:
            header = f.read(4)
            return header == b'%PDF'
    except Exception:
        return False

def download_file(url: str, filepath: str, max_retries: int = 3) -> bool:
    """Downloads a file with retries."""
    if os.path.exists(filepath):
        if is_valid_pdf(filepath):
            logger.info(f"Skipping {filepath}, already exists and is valid.")
            return True
        else:
            logger.warning(f"File {filepath} exists but is not a valid PDF. Redownloading.")
            os.remove(filepath)
            
    for attempt in range(max_retries):
        try:
            logger.info(f"Downloading {url} to {filepath} (Attempt {attempt + 1})")
            headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
            response = requests.get(url, stream=True, timeout=15, headers=headers)
            response.raise_for_status()
            
            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
                    
            if is_valid_pdf(filepath):
                logger.info(f"Successfully downloaded and validated {filepath}")
                return True
            else:
                logger.error(f"Downloaded file {filepath} is not a valid PDF.")
                os.remove(filepath)
                return False
                
        except requests.exceptions.RequestException as e:
            logger.warning(f"Failed to download {url}: {e}")
            if attempt < max_retries - 1:
                time.sleep(2) # wait before retry
            else:
                logger.error(f"Given up on downloading {url}")
                return False

def main():
    logger.info(f"Starting PDF download to {DOCS_DIR}")
    success_count = 0
    
    for url, filename in PDF_SOURCES:
        filepath = os.path.join(DOCS_DIR, filename)
        if download_file(url, filepath):
            success_count += 1
            
        time.sleep(1)
        
    logger.info(f"Finished downloading {success_count}/{len(PDF_SOURCES)} PDFs.")
    
if __name__ == "__main__":
    main()
