from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ExtractorConfig:
    hook_seconds: float = 15.0
    model: str = "small"
    device: str = "cpu"
    compute_type: str = "int8"
    download_retries: int = 2
    keep_media: bool = False

    def __post_init__(self) -> None:
        if self.hook_seconds <= 0 or self.download_retries < 0:
            raise ValueError("hook_seconds must be positive and download_retries nonnegative")
