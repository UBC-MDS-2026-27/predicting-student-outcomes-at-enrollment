"""Extract a file from a ZIP archive"""

from io import BytesIO
from zipfile import BadZipFile, ZipFile

def extract_csv_from_zip(archive, member = "data.csv"):
    """Extracts a csv file from a ZIP archive. 

    Parameters
    ----------
    archive : bytes
        The contents of a ZIP file.
    member : str, optional
        The name of the file to extract (default "data.csv").

    Returns
    -------
    bytes
        The contents of member without changes.

    Raises
    ------
    ValueError
        If the archive is not a valid ZIP file or does not contain member.
    """

    try:
        with ZipFile(BytesIO(archive)) as dataset:
            return dataset.read(member)
    except BadZipFile as error:
        raise ValueError("Invalid ZIP archive.") from error
    except KeyError as error:
        raise ValueError(f"The ZIP is missing {member}") from error