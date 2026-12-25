# Python & Conda: Basic Commands

Quick reference to check and maintain the Python setup used for the DSP simulations
(NumPy, SciPy, Matplotlib).

## 1. Check versions

```bash
conda --version            # conda version
python --version           # Python version of the active environment
which python               # which Python is used (should be inside the conda env)
conda info                 # full info: active env, conda/Python versions, channels
```

## 2. Environments

```bash
conda env list             # list all environments (* = active one)
conda activate base        # activate an environment (here: base)
conda deactivate           # leave the current environment
```

Optional: a dedicated environment for the DSP work

```bash
conda create -n dsp python numpy scipy matplotlib
conda activate dsp
```

## 3. Installed packages

```bash
conda list                 # all packages in the active environment
conda list numpy           # only packages whose name matches "numpy"
conda list -n dsp          # packages of another environment without activating it
pip list                   # packages seen by pip (also shows pip-installed ones)
```

Check the DSP libraries directly from Python:

```bash
python -c "import numpy, scipy, matplotlib; print('numpy', numpy.__version__); print('scipy', scipy.__version__); print('matplotlib', matplotlib.__version__)"
```

## 4. Check for updates

```bash
conda update --all --dry-run     # show what WOULD be updated, without changing anything
conda search numpy               # list the versions of numpy available on the channels
pip list --outdated              # pip packages with a newer version available
```

## 5. Install / update packages

```bash
conda install numpy scipy matplotlib        # install
conda update numpy scipy matplotlib         # update specific packages
conda update --all                          # update everything in the active env
conda update -n base conda                  # update conda itself
```

Install from the project's requirements file (run from the `DSP` folder):

```bash
conda install --file Fourier_Analysis_2/requirements.txt
# or with pip:
pip install -r Fourier_Analysis_2/requirements.txt
```

> Tip: inside a conda environment, prefer `conda install` and use `pip` only for packages
> conda does not have. Mixing both for the same package can cause conflicts.

## 6. Test the setup

```bash
conda activate base   # or: conda activate dsp
python Fourier_Analysis_2/main_sim_spectrum_oop.py
```

Two figures should open: the sampled signal and its amplitude spectrum.
