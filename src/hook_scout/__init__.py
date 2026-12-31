"""Public Hook-Scout API."""

from .api import HookExtractor
from .config import ExtractorConfig
from .models import AcquisitionStatus, ExtractionResult, ExtractionStatus, Segment, SourceItem

__version__ = "0.1.0"
__all__ = ["HookExtractor", "ExtractorConfig", "SourceItem", "Segment", "ExtractionResult", "ExtractionStatus", "AcquisitionStatus"]
