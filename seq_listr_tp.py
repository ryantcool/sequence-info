#!/usr/bin/env python3

__author__ = "Ryan Cool"
__version__ = "2025.05.14"
__maintainer__ = "Ryan Cool"
__email__ = "ryan.cool@yale.edu"
__status__ = "Production"

import argparse
import concurrent.futures
import csv
import time
from pathlib import Path
from typing import Dict  # not needed in 3.9 or later

from pydicom import dcmread
from pydicom.dataset import FileDataset
from tqdm import tqdm

original_cwd = Path.cwd()
seq_dict: Dict[int, str] = {}  # for versions earlier than 3.9
# seq_dict: dict[int, str] = {}  # for 3.9 or later


def gather_dcm(subjectid=None) -> Path:
    if not subjectid:
        subjectid = input("enter date_petid: ").strip()
    try:
        # May need to change tmp_path to directory where mr is
        subject_path = next(Path("/data8/data").glob(f"*_mr/{subjectid}"), None)
        if not subject_path:
            raise FileNotFoundError(
                f"No matching subject path found for: {subjectid}"
            )
    except Exception as e:
        print("Error occured: ", e)
        raise

    for subfolder in ["3d_dicom_orig", "dummy_3d_dicom", "3d_dicom"]:
        dicom_dir = subject_path / subfolder
        if dicom_dir.is_dir():
            return dicom_dir

    raise FileNotFoundError(
        "No suitable subdirectory (3d_dicom_orig, dummy_3d_dicom, 3d_dicom) found."
    )


def file_org(file_path: Path) -> None:
    try:
        dcm_data: FileDataset = dcmread(str(file_path))
        seq_name = str(dcm_data.SeriesDescription)
        seq_num = int(dcm_data.SeriesNumber)
        seq_dict[seq_num] = seq_name
    except Exception as e:
        print("Error occurred: ", e)
        pass


def output(data, subjectid=None, to_csv=None, timer_start=None):
    if to_csv:
        sorted_keys = sorted(data.keys())
        fieldnames = ["SubjectID"] + [f"Sequence_{num}" for num in sorted_keys]
        row = {"SubjectID": subjectid}
        for num in sorted_keys:
            row[f"Sequence_{num}"] = data.get(num, "")

        file_exists = Path(to_csv).is_file()

        try:
            csv_path = Path(original_cwd) / Path(to_csv).name
            with open(csv_path, "a", newline="") as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                if not file_exists:
                    writer.writeheader()
                writer.writerow(row)
        except Exception as e:
            print(f"CSV writing error: {e}")
    else:
        print("\nThis subject had these runs done:\n")
        for x, y in sorted(data.items()):
            print(x, y)
        end = time.time()
        print(f"\nTime taken to complete: {end - timer_start:.2f}s\n")


def parse_arguments():
    parser = argparse.ArgumentParser(
        description="Output Sequence names from dicom data"
    )
    parser.add_argument(
        "--csv-file", type=str, nargs="?", help="Output CSV file name"
    )
    parser.add_argument(
        "subjectid", type=str, nargs="?", help="Subject ID or data tag"
    )
    return parser.parse_args()


def main():
    args = parse_arguments()
    dicom_path = gather_dcm(subjectid=args.subjectid)
    start = time.time()
    dcm_files = [
        file
        for file in dicom_path.iterdir()
        if file.name.startswith(("MR", "SC"))
    ]

    with concurrent.futures.ThreadPoolExecutor() as executor:
        for _ in tqdm(executor.map(file_org, dcm_files), total=len(dcm_files)):
            pass
    output(
        seq_dict,
        subjectid=args.subjectid,
        to_csv=args.csv_file,
        timer_start=start,
    )


if __name__ == "__main__":
    main()
