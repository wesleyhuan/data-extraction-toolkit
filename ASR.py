from datetime import datetime
import json
import os
from faster_whisper import WhisperModel

def transcribe_audio(file_path, save_path="./output/asr_outputs.jsonl"):
    # ── try GPU, fallback to CPU ──────────────
    try:
        model = WhisperModel("base", device="cuda", compute_type="float16")
        print("Using GPU for ASR")
    except Exception as e:
        print(f"GPU failed: {e}")
        print("Falling back to CPU...")
        model = WhisperModel("base", device="cpu", compute_type="int8")  # CPU 用 int8

    # ── transcribe ─────────────────────────────────────────
    try:
        segments, info = model.transcribe(file_path)
        print(f"📄 Detected language: {info.language} ({info.language_probability:.2f})")

        all_text = []
        for segment in segments:
            print(f"[{segment.start:.2f} - {segment.end:.2f}] {segment.text}")
            all_text.append(segment.text)

        full_text = " ".join(all_text)
        result = {
            "asr": file_path,
            "extracted_at": datetime.now().isoformat(),
            "content": full_text
        }
        os.makedirs(os.path.dirname(save_path) or ".", exist_ok=True)
        with open(save_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(result, ensure_ascii=False) + "\n")
        return full_text[:500]

    except Exception as e:
        print(f"Error during transcription: {e}")
        return ""

if __name__ == "__main__":
    audio_file = r"C:\Users\wesle\Desktop\HW\hw3\test_data\audio\sample-0.mp3"
    transcribe_audio(audio_file)