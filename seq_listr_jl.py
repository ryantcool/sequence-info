#!/usr/bin/env python3

__author__ = "Ryan Cool"
__version__ = "2025.03.12"
__maintainer__ = "Ryan Cool"
__email__ = "ryan.cool@yale.edu"
__status__ = "Production"

import glob
import os
import sys
import time
from typing import Dict  # not needed in 3.9 or later

from joblib import Parallel, delayed
from pydicom import dcmread
from pydicom.dataset import FileDataset
from tqdm import tqdm

seq_dict: Dict[int, str] = {}  # for versions earlier than 3.9
# seq_dict: dict[int, str] = {}  # for 3.9 or later
set_jobs: int = (os.cpu_count() or 2) * 2


def gather_dcm():
    subj = input("enter date_petid: ") if len(sys.argv) == 1 else sys.argv[1]
    try:
        # May need to change tmp_pth to directory where mr is
        tmp_pth = glob.glob(f"/data8/data/*_mr/{subj}")[0]
        os.chdir(tmp_pth)
    except Exception as e:
        print("Error occured: ", e)

    if os.path.isdir("3d_dicom_orig"):
        os.chdir("3d_dicom_orig")
    elif os.path.isdir("dummy_3d_dicom"):
        os.chdir("dummy_3d_dicom")
    elif os.path.isdir("3d_dicom"):
        os.chdir("3d_dicom")
    else:
        raise FileNotFoundError(
            "No suitable subdirectory (3d_dicom_orig, dummy_3d_dicom, 3d_dicom) found."
        )


def file_org(file: str) -> Dict[int, str]:
    dcm_data: FileDataset = dcmread(file)
    seq_name = str(dcm_data.SeriesDescription)
    seq_num = int(dcm_data.SeriesNumber)
    return {seq_num: seq_name}


def main():
    gather_dcm()
    start = time.time()
    dcm_files = [
        file
        for file in os.listdir()
        if file.startswith("MR") or file.startswith("SC")
    ]
    results = Parallel(n_jobs=set_jobs, timeout=10)(
        delayed(file_org)(file)
        for file in tqdm(dcm_files, desc="Processing Files")
    )
    for result in results:
        seq_dict.update(result)
    print("\nThis subject had these runs done:\n")
    for x, y in sorted(seq_dict.items()):
        print(x, y)
    end = time.time()
    print(f"\nTime taken to complete: {end - start:.2f}s\n")


if __name__ == "__main__":
    main()
