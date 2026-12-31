from hook_scout import HookExtractor
from hook_scout.media.yt_dlp import YtDlpResolver
from hook_scout.output.exporter import export_result

url = "https://www.instagram.com/reel/DhgpClNISJp"

extractor = HookExtractor(
    model="small",
    device="cpu",
    compute_type="int8",
    hook_seconds=15,
    resolver=YtDlpResolver(),
)

result = extractor.extract(url)
export_result(result, "hook-scout-output")

print(f"Status: {result.status.value}")
print(f"Acquisition: {result.acquisition_status.value}")
print(f"Transcript: {result.transcript}")
if result.error:
    print(f"Error: {result.error}")
