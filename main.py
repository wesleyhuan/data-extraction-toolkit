import gradio as gr
from run_trafilatura import run_trafilatura
from OCR import run_ocr
from ASR import transcribe_audio
from preprocess_data import preprocess_from_jsonl
import pandas as pd

def run_batch_urls(urls_text):
    urls = [u.strip() for u in urls_text.strip().split("\n") if u.strip()]
    results = []
    for url in urls:
        text = run_trafilatura(url)
        status = f"✅ {url}\n{text[:300]}" if text else f"❌ {url} — Failed"
        results.append(status)
    return "\n\n---\n\n".join(results)

with gr.Blocks() as demo:
    with gr.Tab("🌐 Web Extraction"):
        with gr.Tab("Single URL"):
            url_input = gr.Textbox(label="Enter URL")
            single_output = gr.Textbox(label="Extracted Text")
            gr.Button("Extract").click(run_trafilatura, url_input, single_output)

        with gr.Tab("Batch URLs"):
            batch_input = gr.Textbox(
                label="Enter URLs (one per line)",
                lines=8,
                placeholder="https://arxiv.org/html/...\nhttps://arxiv.org/html/..."
            )
            batch_output = gr.Textbox(label="Batch Results", lines=15)
            gr.Button("Extract All").click(run_batch_urls, batch_input, batch_output)
    
    with gr.Tab("🖼️ OCR"):
        file_input = gr.File(
            label="Upload Image or PDF",
            file_types=[".png", ".jpg", ".jpeg", ".bmp", ".tiff", ".pdf"]  # strict file types for better UX
        )
        ocr_output = gr.Textbox(label="OCR Text", lines=10)
        gr.Button("Perform OCR").click(
            # gr.File is an object, we need to .name to get the path
            fn=lambda f: run_ocr(f.name) if f else "⚠️ Please upload an image or PDF first.",
            inputs=file_input,
            outputs=ocr_output
        )

    with gr.Tab("🎙️ ASR"):
        audio_input = gr.Audio(
            label="Upload Audio or Record",
            type="filepath",                        # 傳給 function 的是路徑字串
            sources=["upload", "microphone"]        # 可上傳或直接錄音
        )
        asr_output = gr.Textbox(label="Transcribed Text", lines=10)
        gr.Button("Transcribe Audio").click(transcribe_audio, audio_input, asr_output)

    with gr.Tab("🧹 Data Preprocessing"):
        jsonl_input = gr.File(
            label="Upload JSONL File",
            file_types=[".jsonl"]            # ✅ 限定只能上傳 .jsonl
        )
        preprocess_output = gr.Textbox(label="Preprocessed Data Sample", lines=15)
        gr.Button("Preprocess Data").click(
            # ✅ 同 OCR，取 .name 拿路徑
            fn=lambda f: preprocess_from_jsonl(f.name) if f else "⚠️ Please upload a .jsonl file first.",
            inputs=jsonl_input,
            outputs=preprocess_output
        )

demo.launch()
