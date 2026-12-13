"""云依 C1 · 视频配音。默认使用 CPU，参考音频与文本只在本机处理。"""
import argparse
from datetime import datetime
from functools import lru_cache
import hashlib
import json
import os
from pathlib import Path
import re
import threading
import sys

os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
os.environ.setdefault("GRADIO_ANALYTICS_ENABLED", "False")
ROOT = Path(__file__).resolve().parent
VOICE = ROOT / "voice"
CONFIG = json.loads((VOICE / "voice.json").read_text(encoding="utf-8"))
REF = VOICE / CONFIG["reference"]
OUT = ROOT / "outputs"
LOCK = threading.Lock()


def segments(text):
    if not text.strip() or len(text) > 1200:
        raise ValueError("请输入 1 至 1200 字的配音稿。")
    parts = []
    for line in text.splitlines():
        line = line.strip()
        while len(line) > 36:
            cuts = [m.end() for m in re.finditer(r"[。！？；，、,!?\s]", line[:36])]
            cut = cuts[-1] if cuts and cuts[-1] >= 10 else 36
            parts.append(line[:cut].strip())
            line = line[cut:].strip()
        if line:
            parts.append(line)
    if not any(c.isalnum() for c in text):
        raise ValueError("请在标点之外输入一些文字。")
    return parts


def check_voice():
    if hashlib.sha256(REF.read_bytes()).hexdigest() != CONFIG["sha256"]:
        raise ValueError("参考音频校验失败，请从原版压缩包恢复 voice 文件夹。")


@lru_cache(maxsize=1)
def load():
    check_voice()
    import torch
    from huggingface_hub import hf_hub_download
    from qwen_tts import Qwen3TTSModel

    torch.set_num_threads(min(5, os.cpu_count() or 1))
    if torch.get_num_interop_threads() != 1:
        torch.set_num_interop_threads(1)
    folder = os.environ.get("YUNYI_MODEL")
    if not folder:
        # A pinned revision lets completed files work offline after an interrupted download.
        for name in ("config.json", "generation_config.json", "merges.txt",
                     "preprocessor_config.json", "tokenizer_config.json", "vocab.json",
                     "speech_tokenizer/config.json", "speech_tokenizer/configuration.json",
                     "speech_tokenizer/preprocessor_config.json",
                     "speech_tokenizer/model.safetensors", "model.safetensors"):
            file = hf_hub_download(repo_id=CONFIG["model"], revision=CONFIG["revision"],
                                   filename=name)
        folder = Path(file).parent
    path = Path(folder).expanduser().resolve()
    if not (path / "speech_tokenizer/model.safetensors").is_file():
        raise ValueError("请检查模型目录，缺少 speech_tokenizer/model.safetensors。")
    for name, digest in {
        "model.safetensors": "180b3b10eb1c9f1b4db7806d5475bae3071c0243c299d49926bab1da3b6946f6",
        "speech_tokenizer/model.safetensors": "836b7b357f5ea43e889936a3709af68dfe3751881acefe4ecf0dbd30ba571258",
    }.items():
        with (path / name).open("rb") as weight:
            if hashlib.file_digest(weight, "sha256").hexdigest() != digest:
                raise ValueError(f"模型校验失败，请核对版本或重新下载 {name}。")
    model = Qwen3TTSModel.from_pretrained(
        str(path), device_map="cpu", dtype=torch.float32,
        attn_implementation="eager", local_files_only=True)
    with torch.inference_mode():
        prompt = model.create_voice_clone_prompt(
            ref_audio=str(REF), ref_text=CONFIG["reference_text"],
            x_vector_only_mode=CONFIG["x_vector_only_mode"])
    return model, prompt


def synthesize(text, pause=350, progress=print):
    lines = segments(text)
    if not 0 <= pause <= 2000:
        raise ValueError("停顿需在 0 至 2000 毫秒之间。")
    with LOCK:
        progress("正在准备云依，首次运行会下载约 2.5 GB 模型，请看启动窗口。")
        import torch
        import numpy as np
        import soundfile as sf
        model, prompt = load()
        audio = []
        with torch.inference_mode():
            for index, line in enumerate(lines, 1):
                progress(f"正在配音 · 第 {index} / {len(lines)} 段")
                torch.manual_seed(CONFIG["seed"])
                waves, rate = model.generate_voice_clone(
                    text=line, language=CONFIG["language"], voice_clone_prompt=prompt,
                    non_streaming_mode=CONFIG["non_streaming_mode"],
                    max_new_tokens=CONFIG["max_new_tokens"],
                    subtalker_dosample=CONFIG["subtalker_dosample"])
                if audio:
                    audio.append(np.zeros(round(pause * rate / 1000), dtype=np.float32))
                audio.append(np.asarray(waves[0], dtype=np.float32).reshape(-1))
        OUT.mkdir(exist_ok=True)
        dest = OUT / datetime.now().strftime("Yunyi-%Y%m%d-%H%M%S-%f.wav")
        sf.write(dest, np.concatenate(audio), rate, subtype="PCM_16")
        return str(dest)


def interface():
    import gradio as gr

    def render(text, pause, progress=gr.Progress()):
        try:
            path = synthesize(text, pause, lambda msg: progress(None, desc=msg))
            return path, path
        except Exception as exc:
            print(repr(exc), file=sys.stderr)
            raise gr.Error(f"生成失败，请查看启动窗口。{exc}") from exc

    with gr.Blocks(title="云依 · 配音室", theme=gr.themes.Soft(primary_hue="indigo"),
                   analytics_enabled=False) as ui:
        gr.Markdown("# 云依 · 配音室\n普通话　/　千千工作台篇同款　/　本机合成")
        with gr.Row():
            with gr.Column(scale=3):
                text = gr.Textbox(label="配音稿", lines=7, max_lines=16,
                                  value="每天打开新对话，她都在这里等我。",
                                  info="换行可分段。建议每行一句，最多 1200 字。")
                pause = gr.Slider(0, 2000, value=350, step=50, label="段间停顿（毫秒）")
                run = gr.Button("生成配音", variant="primary")
            with gr.Column(scale=2):
                gr.Audio(str(REF), label="试听原始音色", interactive=False)
                player = gr.Audio(label="配音结果", interactive=False, format="wav")
                download = gr.File(label="下载 WAV", interactive=False)
        gr.Markdown("首次生成会下载模型。成品也会自动保存在程序旁的 outputs 文件夹。")
        run.click(render, inputs=[text, pause], outputs=[player, download], concurrency_limit=1)
    return ui


def main():
    parser = argparse.ArgumentParser(description="云依本地配音")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--text")
    group.add_argument("--file", type=Path)
    parser.add_argument("--pause", default=350, type=int)
    args = parser.parse_args()
    check_voice()
    if args.text is not None or args.file is not None:
        text = args.file.read_text(encoding="utf-8-sig") if args.file else args.text
        print(synthesize(text, args.pause))
    else:
        OUT.mkdir(exist_ok=True)
        interface().launch(server_name="127.0.0.1", inbrowser=True, share=False,
                           allowed_paths=[str(OUT), str(REF)])


if __name__ == "__main__":
    main()
