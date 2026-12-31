from hook_scout import HookExtractor

extractor = HookExtractor()
result = extractor.extract("/path/to/authorized-video.mp4")
print(result.to_dict())
