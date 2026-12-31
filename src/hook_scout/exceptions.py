class HookScoutError(Exception):
    """Base error."""


class MissingDependencyError(HookScoutError):
    """Optional tool unavailable."""


class SourceFormatError(HookScoutError):
    """Invalid research input."""


class MediaError(HookScoutError):
    """Media processing failed."""
