# API and result contract

`SourceItem` carries the original URL or path, optional source ID and creator, arbitrary research metadata, the input JSON filename, the research export's `source_file`, and snapshot timestamp. `MonidAdapter` retains every field in `selected_reels`; ID, URL, and creator are promoted to top-level fields and the other fields remain in `metadata`.

`AcquisitionStatus` distinguishes acquired, unavailable, unsupported, and failed media. `ExtractionStatus` distinguishes transcribed speech, no speech, acquisition failure, missing FFmpeg, audio failure, STT failure, and duplicate source ID. Result JSON includes both statuses so a failed download cannot appear as successful transcription.

The requested opening window defaults to 15 seconds. FFmpeg stops at that limit or the end of shorter media. `actual_window_seconds` comes from the extracted WAV frame count. Segments have start and end times relative to the media opening. Results contain transcription settings for traceability. Engagement counts are observations only.
