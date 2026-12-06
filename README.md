# sequence-info

## Prerequisites

### Install miniconda

- If you don't already have miniconda installed, you can install it by openning a terminal on the linux host you're looking to install it on and running the command below:

  `curl -O https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh`

- Or by reading the installation guide **[here](https://www.anaconda.com/docs/getting-started/miniconda/install/linux-install)**

  >- If you don't want to use conda, just make sure the Python packages listed under **dependencies** in the **environment.yml** file are installed in whichever Python environment you're using and jump straight to the *Run the script* section.

## Clone the repo and cd into it

- `git clone https://codeberg.org/ryantcool/sequence-info.git && cd sequence-info`

## Create the conda env

- `conda create -f ./environment.yml`

## Activate the conda env

- `conda activate sequence-info`

## Run the script

- `./list_sequences.py /path/to/dicom/folder/`
