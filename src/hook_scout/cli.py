"""Optional Typer interface over HookExtractor."""

from pathlib import Path


def main() -> None:
    try:
        import typer
    except ImportError as exc:
        raise SystemExit("Install hook-scout[cli] to use the hook-scout command") from exc

    from hook_scout import HookExtractor
    from hook_scout.media.yt_dlp import YtDlpResolver
    from hook_scout.output.exporter import export_result

    app = typer.Typer(help="Extract opening speech from authorized media")

    @app.command()
    def extract(
        input: Path | None = typer.Option(None, "--input", help="Monid JSON export"),
        url: str | None = typer.Option(None, "--url", help="Media file, direct URL, or Reel page"),
        hook_seconds: float = typer.Option(15, "--hook-seconds"),
        model: str = typer.Option("small", "--model"),
        device: str = typer.Option("cpu", "--device"),
        compute_type: str = typer.Option("int8", "--compute-type"),
        output_dir: Path = typer.Option(Path("hook-scout-output"), "--output-dir"),
        keep_media: bool = typer.Option(False, "--keep-media"),
    ) -> None:
        if (input is None) == (url is None):
            raise typer.BadParameter("Supply exactly one of --input or --url")
        extractor = HookExtractor(
            model=model,
            device=device,
            compute_type=compute_type,
            hook_seconds=hook_seconds,
            keep_media=keep_media,
            resolver=YtDlpResolver(),
        )
        if input is not None:
            results = extractor.extract_from_monid(input, output_dir)
        else:
            result = extractor.extract(url or "", output_dir)
            export_result(result, output_dir)
            results = [result]
        for result in results:
            typer.echo(f"{result.source.source_id or result.source.source}: {result.status.value}")
        if any(result.error for result in results):
            raise typer.Exit(1)

    app()


if __name__ == "__main__":
    main()
