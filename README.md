# Hook-Scout

Hook-Scout is a Python 3.11+ library for transcribing the opening audio of media you are authorized to access. It reports speech, not a validated hook or a measure of effectiveness.

## Set up a Python environment

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[transcribe,resolve,cli]'
export HF_TOKEN="your-hugging-face-token"
```

Set `HF_TOKEN` in the environment before running Hook-Scout so the model download can authenticate with Hugging Face. Replace the placeholder with your token; keep it out of source files and version control. Install FFmpeg separately and ensure `ffmpeg` is on `PATH`. `faster-whisper` runs with the default `small` model on CPU using `int8`; the first use may download model weights. No GPU is required. Minimal `pip install hook-scout` has no STT, resolver, or CLI runtime dependencies. Install only the extras you need.

## Python API

### One URL to one JSON result

```python
import json

from hook_scout import HookExtractor
from hook_scout.media.yt_dlp import YtDlpResolver

extractor = HookExtractor(
    model="small",
    device="cpu",
    compute_type="int8",
    hook_seconds=15,
    resolver=YtDlpResolver(),
)
result = extractor.extract("https://www.instagram.com/reel/DhgpClNISJp")
json_result = json.dumps(result.to_dict(), ensure_ascii=False)
print(json_result)
```

`extract()` processes one URL and returns an `ExtractionResult`. `to_dict()` gives a JSON-ready dictionary; `json.dumps()` turns it into a JSON string for your application. The result contains `status`, `acquisition_status`, and `error`, including when media acquisition or transcription fails. The optional resolver handles publicly accessible Reel pages. Local files and direct media URLs do not require `yt-dlp`.

### Loop over a Monid JSON export

```python
import json

from hook_scout import HookExtractor
from hook_scout.media.yt_dlp import YtDlpResolver

extractor = HookExtractor(resolver=YtDlpResolver())
results = extractor.extract_from_monid("research/evalforge-hook-library.json")
for result in results:
    json_result = json.dumps(result.to_dict(), ensure_ascii=False)
    print(json_result)
```

`extract_from_monid()` reads each `selected_reels` entry, feeds its Reel URL to the extractor, and returns one result per entry. It preserves Reel IDs, metadata, the research source filename, and the snapshot timestamp. Pass an output directory as the second argument, such as `extract_from_monid("research/evalforge-hook-library.json", "results")`, to also write per-Reel JSON and TXT files. Its `video_url_available` field is metadata, not a downloadable URL.

`HookExtractor.extract` also accepts a local file, a direct media URL, or a `SourceItem`. `extract_batch` accepts `SourceItem` objects and runs sequentially, reusing the transcription model. An optional `MediaResolver` can replace the `yt-dlp` adapter. `SourceAdapter`, `AudioExtractor`, and `Transcriber` protocols allow other implementations.

Each `ExtractionResult` has `status`, `acquisition_status`, `error`, `requested_window_seconds`, `actual_window_seconds`, timestamped `segments`, `transcript`, source metadata, and transcription settings. `no_speech_detected` means transcription succeeded without speech. `transcribed` means speech was detected; it does not classify a semantic hook. Result objects provide `to_dict()`.

When `output_dir` is set for a batch, Hook-Scout writes one JSON and one readable TXT file per source ID. Duplicate IDs receive `duplicate_source_id` results and separate `-duplicate-NNNN` filenames. Output filenames are deterministic; reruns overwrite matching outputs. The same paths are available through `hook_scout.output.exporter.export_result`. Temporary downloads and opening audio are removed after each item. `keep_media=True` retains downloaded media only when `output_dir` is provided. Local source files are never deleted.

## CLI

```bash
hook-scout extract --input research/evalforge-hook-library.json --output-dir results
hook-scout extract --url 'https://www.instagram.com/reel/...' --hook-seconds 15
hook-scout extract --url /path/to/video.mp4 --model small --device cpu --compute-type int8
```

The CLI requires `hook-scout[cli]`; Reel page resolution also requires `hook-scout[resolve]`. Only publicly accessible media may resolve. Hook-Scout supplies no credentials, does not bypass access controls, and does not download media without a user-initiated extraction call. Direct URLs must point to supported media files. Download, FFmpeg, and STT failures are reported separately in result JSON.

## Development and PyPI Publishing

### End-user installation

After the first release is published to PyPI, install the package with `python -m pip install hook-scout`. Add only the extras needed for your use: `hook-scout[transcribe]` for `faster-whisper`, `hook-scout[resolve]` for `yt-dlp`, or `hook-scout[cli]` for the command-line interface. For all three, use `hook-scout[all]`. FFmpeg is a separate system installation. The default transcription settings use CPU and `int8`; CPU compatibility is **Pending Manual QA**.

### Developer setup and manual QA

Run the following commands on the development server. They have not been executed for this packaging change, and every check below is **Pending Manual QA**.

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[all,dev]'
python -m pip install --upgrade build twine
python -m build
python -m twine check dist/*
```

Inspect both `dist/*.whl` and `dist/*.tar.gz` to confirm they contain the intended package and metadata, and no virtual environments, research files, downloaded media, or generated transcripts. Check the package name and version in the distribution metadata. Then use a fresh virtual environment for installation and import checks:

```bash
python3.11 -m venv /tmp/hook-scout-package-qa
/tmp/hook-scout-package-qa/bin/python -m pip install dist/*.whl
/tmp/hook-scout-package-qa/bin/python -c 'import hook_scout; from hook_scout import HookExtractor, ExtractorConfig, SourceItem, Segment, ExtractionResult, ExtractionStatus, AcquisitionStatus; print(hook_scout.__version__)'
/tmp/hook-scout-package-qa/bin/python -m pip show hook-scout
wheel=$(find dist -maxdepth 1 -name '*.whl' -print -quit)
/tmp/hook-scout-package-qa/bin/python -m pip install "${wheel}[transcribe]"
/tmp/hook-scout-package-qa/bin/python -m pip install "${wheel}[resolve]"
/tmp/hook-scout-package-qa/bin/python -m pip install "${wheel}[cli]"
/tmp/hook-scout-package-qa/bin/hook-scout --help
```

Confirm that each optional group installs and that a CPU-only extraction runs with `device="cpu"` and `compute_type="int8"` on the development server. This runtime check needs suitable authorized media, FFmpeg, and any model download access. Wheel installation, public imports, optional dependencies, CLI availability, and CPU operation are **Pending Manual QA**. Do not treat a passing build alone as runtime verification.

### Trusted Publishing and first release

Create the GitHub repository environment `pypi` in `ronin1770/hook-scout`. Configure a pending Trusted Publisher on PyPI with project `hook-scout`, owner `ronin1770`, repository `hook-scout`, workflow `publish.yml`, and environment `pypi`. These names must match exactly. No PyPI API token or password is needed in the repository. The GitHub environment and PyPI publisher configuration are **Pending Manual QA**.

For a future release, update `pyproject.toml` and `src/hook_scout/__init__.py` to the same `X.Y.Z` version, complete manual QA, and obtain separate publication approval. Then create a `vX.Y.Z` tag on the intended commit and publish a GitHub Release for that tag. Publishing the Release starts the workflow: it rejects pre-releases and tags that do not match the package version, builds the wheel and source distribution, runs `twine check`, and publishes to PyPI using GitHub OIDC through the `pypi` environment. Draft releases do not trigger publication. Do not create the tag or Release until release approval has been given.
