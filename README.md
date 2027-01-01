<div align="center">

<img src="assets/banner.svg" alt="TinyASR Local Banner" width="100%" />

<p>
  <a href="https://huggingface.co/TelegramMessenger/TinyASR"><img src="https://img.shields.io/badge/Model-TelegramMessenger%2FTinyASR-f5a649?style=for-the-badge&logo=huggingface&logoColor=white" alt="HuggingFace Model" /></a>
  <a href="https://github.com/dkaraush/tinyasr"><img src="https://img.shields.io/badge/Engine-dkaraush%2Ftinyasr-18181b?style=for-the-badge&logo=github&logoColor=white" alt="Engine Repo" /></a>
  <img src="https://img.shields.io/badge/Languages-75-27272a?style=for-the-badge" alt="75 Languages" />
  <img src="https://img.shields.io/badge/Runtime-WebAssembly%20MT-09090b?style=for-the-badge&logo=webassembly&logoColor=white" alt="WebAssembly MT" />
</p>

<p>
  <strong>A minimal obsidian local web interface for <a href="https://huggingface.co/TelegramMessenger/TinyASR">TelegramMessenger/TinyASR</a>.</strong><br/>
  Zero audio leaves your machine — powered by multi-threaded WebAssembly with automatic local model caching.
</p>

</div>

---

## ✨ Features

| Feature | Details |
| :--- | :--- |
| **100% On-Device** | Runs directly in your browser via WebAssembly (`tinyasr-mt-relaxed.wasm` + `COOP/COEP` headers from `server.py`). |
| **75 Languages & Variants** | Supports **Auto-detect** (`tinylid`) plus all **37 quantized INT4 model packs** (including Persian `fa`, English, Arabic + 11 dialects, Chinese, Japanese, Korean, and more). |
| **Custom Model Filter & Search** | Built-in dropdown separating **Downloaded** (offline-ready) and **Available to download** models with live search and cache badges. |
| **Voice Stage & Live Equalizer** | Glossy dark acoustic orb with animated layered waveform reacting to microphone input, live streaming captions, and amber stop ring. |
| **Custom Obsidian Audio Player** | Sleek dark pill player with interactive scrub seek bar, playback speed (`1× / 1.25× / 1.5× / 2×`), delete audio button, and **Re-run** transcription. |
| **Re-transcribe (`Re-run`)** | Switch model, language, or decode quality (`Beam 1` fast / `Beam 4` accurate) and re-run the same recorded voice or uploaded file with one click. |
| **Edge-Glow Drag & Drop** | Drop any audio or video file anywhere on the window with a full-screen edge-glow `Drop here` overlay. |
| **Exports & Synced Playback** | Click any word in the transcript to jump playback to its timestamp. Copy text or export **`TXT`**, **`SRT`**, and **`WAV`** (16 kHz mono). |
| **RTL & Typography** | Automatic bidirectional text (`unicode-bidi: plaintext`) paired with `Plus Jakarta Sans` and `Vazirmatn`. |

---

## 🚀 Quick Start (Clone & Run)

No Rust, Node, or npm build required — only **Python 3** is needed to serve the local WebAssembly app with `COOP/COEP` headers.

```bash
git clone https://github.com/Artin990/TinyAsr.git
cd TinyAsr
```

### Windows
Double-click **`start.bat`**, or run:
```bash
python server.py
```

### macOS / Linux
```bash
python3 server.py
```

Then open:
```text
http://127.0.0.1:8080/web/
```

---

## 📦 How Models Work

The repository already ships the **WebAssembly runtime**, the **3 small core helper models**, and the **Persian + English/Russian/Ukrainian** speech models so they work offline immediately after cloning:
- `models/silero_vad.onnx.gz` — Voice Activity Detection (`1.85 MB`)
- `models/tinypar.tpar.gz` — Automatic paragraph splitting (`0.68 MB`)
- `models/tinylid.bin.gz` — Spoken language identification (`3.70 MB`)
- `models/fa.tzf.gz` — Persian speech model (`34.16 MB`)
- `models/en-ru-uk.tzf.gz` — English, Russian, Ukrainian speech model (`31.85 MB`)

The other **35 speech model packs** (`*.tzf.gz`, ~30–39 MB each) are **excluded from git** to keep cloning fast and lightweight. On first use of any other language, `server.py` automatically downloads it once from Hugging Face (with GitHub fallback) and caches it inside `models/` for **100% offline use** afterwards.

> **Tip:** For Persian or music/noisy audio, pick **`Persian`** directly from **Models & Settings → Speech model** instead of `Auto-detect` for much better accuracy.

---

## 📁 Project Structure

```text
TinyAsr/
├── assets/
│   └── banner.svg          # Animated SVG hero banner
├── models/
│   ├── en-ru-uk.tzf.gz     # English, Russian, Ukrainian (included)
│   ├── fa.tzf.gz           # Persian (included)
│   ├── silero_vad.onnx.gz  # Core VAD model (included)
│   ├── tinylid.bin.gz      # Language ID model (included)
│   └── tinypar.tpar.gz     # Paragraph model (included)
├── web/
│   ├── index.html          # Local obsidian web interface
│   ├── logo.png            # App logo / favicon
│   ├── sw.js               # Service worker fallback for COOP/COEP
│   └── tinyasr*.wasm       # Prebuilt WebAssembly runtimes
├── server.py               # Local HTTP server with COOP/COEP & model cache proxy
└── start.bat               # One-click Windows launcher
```

---

## 🙏 Credits

- Speech models & architecture: [TelegramMessenger/TinyASR](https://huggingface.co/TelegramMessenger/TinyASR)
- Inference engine & WebAssembly builds: [dkaraush/tinyasr](https://github.com/dkaraush/tinyasr)
