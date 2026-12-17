# Background removal

This project uses the open-source [BackgroundRemover](https://github.com/nadermx/backgroundremover) tool to remove image and video backgrounds. Put media in `input/`, run the processor, and find the results in `output/`.

## Requirements

- Windows 10 or newer
- Python 3.10 or newer (the Python launcher, `py`, is recommended)
- An internet connection for setup and the first run, when the AI model is downloaded

The setup script creates a project-local `.venv` and installs CPU-enabled PyTorch 2.5.1, BackgroundRemover, and FFmpeg/ffprobe. The PyTorch version is pinned for compatibility with the model checkpoint format used by BackgroundRemover. Processing works without a CUDA-capable graphics card.

## First-time setup

Open PowerShell in this repository's folder and run:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\setup.ps1
```

Setup may take a while because PyTorch and FFmpeg are large downloads. It only needs to be run once (or again if you want to recreate/update the environment).

## Run background removal

1. Copy images and videos into `input/`. Subfolders are also searched.
2. From the repository folder, run:

	```powershell
	powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\run.ps1
	```

3. Find the results under `output/`. The folder structure from `input/` is preserved.

Supported images: `.jpg`, `.jpeg`, `.png`, `.heic`, `.heif`. Images are saved as PNG with transparency.

Supported videos: `.mp4`, `.mov`, `.webm`, `.ogg`, `.gif`. Videos are saved as transparent `.mov` files. Transparent video support varies by player; use a video editor that supports alpha channels if your regular player shows a solid or distorted background.

Output names have `.no-background` added before the output extension. For example, `input\portrait.jpg` becomes `output\portrait.jpg.no-background.png`, and `input\clip.mp4` becomes `output\clip.mp4.no-background.mov`. Existing output files are skipped rather than overwritten.

## Optional processing settings

Use a model tuned for people:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\run.ps1 -Model u2net_human_seg
```

Use the smaller, faster model (with potentially lower quality):

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\run.ps1 -Model u2netp
```

Enable alpha matting for finer edge detail (slower):

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\run.ps1 -AlphaMatting
```

The default model is `u2net`, intended for general subjects. To process an updated file again, remove its existing result from `output/` first; existing results are intentionally not replaced.

## Project files

- `scripts/setup.ps1` creates the virtual environment and installs dependencies.
- `scripts/run.ps1` runs the folder processor.
- `scripts/process.py` processes supported media recursively from `input/`.
- `.venv/`, files in `input/`, and generated files in `output/` are excluded from Git.

## Troubleshooting

- **Python not found:** Install Python 3.10 or newer and make sure `py` or `python` is available in PowerShell, then rerun setup.
- **A result already exists:** Remove that result from `output/` and run the processor again.
- **Video transparency looks wrong:** Some media players do not display alpha video correctly. Try opening the `.mov` in a video editor with alpha-channel support.
- **Poor edges or missing parts:** Try `-Alpha-Matting`, or select `-Model u2net_human_seg` for people.