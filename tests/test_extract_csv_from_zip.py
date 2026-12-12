from io import BytesIO
from zipfile import ZipFile
import pytest

from src.extract_csv_from_zip import extract_csv_from_zip


# documentation at https://docs.python.org/3/library/zipfile.html
def make_zip(files):
    """Create a ZIP archive"""
    buffer = BytesIO()
    with ZipFile(buffer, "w") as archive:
        for name, content in files.items():
            archive.writestr(name, content)
    return buffer.getvalue()


# normal case 1
def test_returns_csv_from_zip():
    """Verify that the data passed into the ZIP archive is extracted back in its original form"""
    data = b"Admission grade;Target\n40;Dropout\n75;Graduate\n"
    assert extract_csv_from_zip(make_zip({"data.csv": data})) == data


# normal case 2
def test_ignores_other_zipped_files():
    """Verify that the function returns only the target data file"""
    data = b"Admission grade;Target\n85;Graduate\n"
    otherfile = b"Admission in 2021"
    assert (
        extract_csv_from_zip(
            make_zip({"ADMISSIONDATE.txt": otherfile, "data.csv": data})
        )
        == data
    )


# edge case 1
def test_smallest_file_from_zip():
    """Test that an empty file is unzipped"""
    assert extract_csv_from_zip(make_zip({"data.csv": b""})) == b""


# error case 1
def test_malformed_zip_raises_error():
    """Verify that an error is raised when a non-ZIP archive is passed"""
    data = b"Admission grade;Target\n40;Dropout\n75;Graduate\n"
    with pytest.raises(ValueError, match="Invalid ZIP archive"):
        extract_csv_from_zip(data)
