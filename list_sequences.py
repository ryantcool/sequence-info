#!/usr/bin/env python3

__author__ = "Ryan Cool"
__version__ = "2026.04.10"
__maintainer__ = "Ryan Cool"
__email__ = "ryan.cool@yale.edu"
__status__ = "Production"

import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from pydicom import dcmread, errors
from pydicom.dataset import FileDataset
from pydicom.tag import Tag
from tqdm import tqdm

seq_dict: dict[int, str] = {}
set_jobs: int = (os.cpu_count() or 2) * 2


def get_threads() -> int:
    cpu_count = os.cpu_count()
    if cpu_count is None:
        max_threads: int = 4
    else:
        max_threads = cpu_count // 2
    return max_threads


def gather_path() -> Path | None:
    dcm_file_path = (
        input("enter Path to dicoms folder: ") if len(sys.argv) == 1 else sys.argv[1]
    )
    try:
        dcm_file_path = Path(dcm_file_path)
        return dcm_file_path
    except Exception as e:
        print("Error occured: ", e)
        return None


def file_org(file: str) -> dict[int, str] | None:
    try:
        # Check if File is DICM, return None if not
        with open(file, "rb") as f:
            f.seek(128)
            if f.read(4) != b"DICM":
                return None
        TARGET_TAGS = [
            Tag(0x0008, 0x103E),
            Tag(0x0020, 0x0011),
        ]  # SeriesDescription and SeriesNumber Tags
        # Run dcmread without loading full pixel data and only specific tags needed
        dcm_data: FileDataset = dcmread(
            file, stop_before_pixels=True, specific_tags=TARGET_TAGS
        )
        # Set sequence name to value of SeriesDescription or Unknown if value doesn't exist
        seq_name: str = str(getattr(dcm_data, "SeriesDescription", "Unknown"))
        # Set sequence number to value of SeriesNumber or 999 if value doesn't exist
        seq_num: int = int(getattr(dcm_data, "SeriesNumber", 999))
        # Return values as dictionary
        return {seq_num: seq_name}

    # Exceptions for common Errors that may occur
    except (errors.InvalidDicomError, OSError, FileNotFoundError) as e:
        print("Error occurred: ", e)
        # File is not DICOM, corrupted, or missing
        return None
    except Exception as e:
        # Unexpected error (e.g., permission denied)
        print("Error occurred: ", e)
        return None


def main():
    dcm_file_path: Path | None = gather_path()
    if dcm_file_path is not None:
        start = time.time()
        dcm_files: list = [file for file in dcm_file_path.glob("*")]
        threads = get_threads()
        with ThreadPoolExecutor(max_workers=threads) as executor:
            # Run file_org function on each file in dcm_files
            futures = {executor.submit(file_org, f) for f in dcm_files}
            # Use tqdm and as_completed to update progress bar
            for future in tqdm(
                as_completed(futures), total=len(futures), desc="Processing Files"
            ):
                result = future.result()
                # If result is dict format, update seq_dict
                if isinstance(result, dict):
                    seq_dict.update(result)

        print("\nThis subject had these runs done:\n")
        for seq_num, seq_name in sorted(seq_dict.items()):
            print(seq_num, seq_name)
        end = time.time()
        print(f"\nTime taken to complete: {end - start:.2f}s\n")


if __name__ == "__main__":
    main()
