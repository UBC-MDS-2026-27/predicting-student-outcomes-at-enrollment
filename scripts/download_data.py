"""Download the UCI student outcomes archive and save its original CSV."""

import csv
from io import BytesIO, StringIO
from pathlib import Path
from urllib.request import urlopen
from zipfile import BadZipFile, ZipFile

import click


@click.command()
@click.option("--url", required=True, help="URL of the UCI ZIP archive.")
@click.option(
    "--output",
    required=True,
    type=click.Path(dir_okay=False, path_type=Path),
    help="Destination CSV path, for example data/raw/data.csv.",
)
def main(url, output):
    """Extract data.csv and verify its semicolon-delimited format."""
    if output.suffix.lower() != ".csv":
        raise click.ClickException("The output path must end in .csv.")

    try:
        with urlopen(url, timeout=30) as response:
            archive = BytesIO(response.read())
        with ZipFile(archive) as dataset:
            raw = dataset.read("data.csv")
    except BadZipFile as error:
        raise click.ClickException("Invalid ZIP archive.") from error
    except KeyError as error:
        raise click.ClickException("The ZIP is missing data.csv.") from error
    except (OSError, ValueError) as error:
        raise click.ClickException(f"Download failed: {error}") from error

    try:
        text = StringIO(raw.decode("utf-8-sig"), newline="")
        reader = csv.reader(text, delimiter=";", strict=True)
        header = next(reader, [])
        if len(header) < 2:
            raise click.ClickException("Expected a semicolon-delimited CSV header.")

        rows = 0
        for record in reader:
            if not record:
                continue
            if len(record) != len(header):
                raise click.ClickException(
                    f"Wrong number of fields near CSV line {reader.line_num}."
                )
            rows += 1
        if rows == 0:
            raise click.ClickException("The CSV contains no data records.")
    except (UnicodeDecodeError, csv.Error) as error:
        raise click.ClickException(f"Cannot parse data.csv: {error}") from error

    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(raw)
    click.echo(f"Saved {output} ({rows:,} records, {len(header)} columns).")


if __name__ == "__main__":
    main()
