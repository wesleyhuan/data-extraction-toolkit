import trafilatura
import requests
import json
import os
from datetime import datetime

def run_trafilatura(url, save_path="./output/web_outputs.jsonl"):
    
    try:
        response = requests.get(url, timeout=(5, 30))
        response.raise_for_status()
    except requests.exceptions.RequestException as e:
        print(f"[ERROR] {url}: {e}")
        return

    html = response.text
    try:
        downloaded_text = trafilatura.extract(html, include_comments=False, include_tables=False)
        
        if not downloaded_text:
            print(f"[SKIP] No text extracted from {url}")
            return

        result = {
            "url": url,
            "extracted_at": datetime.now().isoformat(),
            "content": downloaded_text
        }

        # append metadata and content to JSONL file
        os.makedirs(os.path.dirname(save_path) or ".", exist_ok=True)
        with open(save_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(result, ensure_ascii=False) + "\n")

        print(f"[OK] Saved: {url}")
        return downloaded_text[:300]
    except Exception as e:
        print(f"[ERROR] Extraction failed: {e}")
        return



if __name__ == "__main__":
    urls = [
        "https://arxiv.org/html/2605.22384v1",
        "https://arxiv.org/html/2605.22361v1",
        "https://arxiv.org/html/2605.22361v1",
    ]

    for url in urls:
        run_trafilatura(url)