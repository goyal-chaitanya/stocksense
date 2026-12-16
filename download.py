from pathlib import Path
import hashlib
import urllib.request
import zipfile

data = Path(__file__).resolve().parent / "data"
data.mkdir(exist_ok=True)
archive = data / "retail.zip"
if not archive.exists():
    urllib.request.urlretrieve("https://archive.ics.uci.edu/static/public/352/online+retail.zip", archive)
if hashlib.sha256(archive.read_bytes()).hexdigest() != "f5385cbb54bbebf7196389109c6b0621faab0c304e3702548165e71c84aede8b":
    raise ValueError("Unexpected dataset version. Verify the source before proceeding.")
