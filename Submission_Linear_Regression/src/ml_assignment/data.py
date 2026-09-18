"""Tải hai bộ dữ liệu từ UCI Machine Learning Repository."""

import shutil
import ssl
import urllib.request
import zipfile
from pathlib import Path

import certifi


DATASETS = {
    "sgemm": {
        "url": "https://archive.ics.uci.edu/static/public/440/sgemm+gpu+kernel+performance.zip",
        "file": "sgemm_product.csv",
    },
    "bike": {
        "url": "https://archive.ics.uci.edu/static/public/275/bike+sharing+dataset.zip",
        "file": "hour.csv",
    },
}


def download_dataset(project_root, name, force=False):
    info = DATASETS[name]
    data_dir = Path(project_root) / "data" / "raw" / name

    if data_dir.exists() and not force:
        files = list(data_dir.rglob(info["file"]))
        if files:
            return files[0]

    if data_dir.exists() and force:
        shutil.rmtree(data_dir)
    data_dir.mkdir(parents=True, exist_ok=True)

    zip_path = data_dir / (name + ".zip")
    request = urllib.request.Request(info["url"], headers={"User-Agent": "Mozilla/5.0"})
    context = ssl.create_default_context(cafile=certifi.where())

    with urllib.request.urlopen(request, context=context) as response:
        with open(zip_path, "wb") as output_file:
            shutil.copyfileobj(response, output_file)

    with zipfile.ZipFile(zip_path, "r") as zip_file:
        zip_file.extractall(data_dir)
    zip_path.unlink()

    files = list(data_dir.rglob(info["file"]))
    if not files:
        raise FileNotFoundError("Không tìm thấy tệp dữ liệu " + info["file"])
    return files[0]


def download_all(project_root, force=False):
    paths = {}
    for name in DATASETS:
        paths[name] = download_dataset(project_root, name, force)
    return paths
