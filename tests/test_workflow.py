import json
import wave

from hook_scout import AcquisitionStatus, ExtractionStatus, HookExtractor, Segment, SourceItem
from hook_scout.exceptions import MediaError, MissingDependencyError
from hook_scout.output.exporter import export_result


class FakeAudio:
    def extract(self, media, destination, seconds):
        with wave.open(str(destination), "wb") as output:
            output.setnchannels(1)
            output.setsampwidth(2)
            output.setframerate(16000)
            output.writeframes(b"\0\0" * int(16000 * min(seconds, 2)))
        return destination


class FakeSTT:
    def __init__(self, segments):
        self.segments = segments

    def transcribe(self, audio):
        return self.segments, 2.0


def test_local_window_and_export(tmp_path):
    media = tmp_path / "input.mp4"
    media.write_bytes(b"fixture")
    extractor = HookExtractor(
        hook_seconds=15, audio_extractor=FakeAudio(), transcriber=FakeSTT([Segment(0, 1, "hello")])
    )
    result = extractor.extract(SourceItem(str(media), source_id="one"))
    assert result.status == ExtractionStatus.SUCCESS
    assert result.acquisition_status == AcquisitionStatus.ACQUIRED
    assert result.actual_window_seconds == 2
    json_path, txt_path = export_result(result, tmp_path / "out")
    assert json.loads(json_path.read_text())["transcript"] == "hello"
    assert "hello" in txt_path.read_text()


def test_missing_media_and_no_speech(tmp_path):
    extractor = HookExtractor(audio_extractor=FakeAudio(), transcriber=FakeSTT([]))
    missing = extractor.extract(str(tmp_path / "missing.mp4"))
    assert missing.status == ExtractionStatus.ACQUISITION_FAILED
    assert missing.acquisition_status == AcquisitionStatus.UNAVAILABLE
    media = tmp_path / "input.mp4"
    media.write_bytes(b"fixture")
    assert extractor.extract(str(media)).status == ExtractionStatus.NO_SPEECH


def test_duplicate_source_id_has_separate_output(tmp_path):
    media = tmp_path / "input.mp4"
    media.write_bytes(b"fixture")
    extractor = HookExtractor(audio_extractor=FakeAudio(), transcriber=FakeSTT([]))
    results = extractor.extract_batch(
        [SourceItem(str(media), "same"), SourceItem(str(media), "same")], tmp_path / "out"
    )
    assert results[1].status == ExtractionStatus.DUPLICATE
    assert (tmp_path / "out/same.json").exists()
    assert (tmp_path / "out/same-duplicate-0002.json").exists()


class FailingAudio:
    def __init__(self, error):
        self.error = error

    def extract(self, media, destination, seconds):
        raise self.error


class FailingSTT:
    def transcribe(self, audio):
        raise RuntimeError("model unavailable")


def test_distinct_processing_failures(tmp_path):
    media = tmp_path / "input.mp4"
    media.write_bytes(b"fixture")
    missing_ffmpeg = HookExtractor(
        audio_extractor=FailingAudio(MissingDependencyError("install ffmpeg"))
    )
    bad_audio = HookExtractor(audio_extractor=FailingAudio(MediaError("invalid media")))
    bad_stt = HookExtractor(audio_extractor=FakeAudio(), transcriber=FailingSTT())
    assert missing_ffmpeg.extract(str(media)).status == ExtractionStatus.FFMPEG_MISSING
    assert bad_audio.extract(str(media)).status == ExtractionStatus.AUDIO_FAILED
    assert bad_stt.extract(str(media)).status == ExtractionStatus.STT_FAILED
