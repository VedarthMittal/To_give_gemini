# Reproducibility Environment Report

Generated: 2026-06-01T18:26:05.779114+00:00

## Local Runtime

- Python: `3.13.11`
- Python implementation: `CPython`
- Platform: `Windows-11-10.0.26200-SP0`
- Exact installed-package lock: `outputs/reproducibility/requirements-lock.txt`
- Locked distributions: `160`

## MARSopt Provenance

- Installed package version: `0.2.0`
- Installed metadata authors: `Samet Copur <sametcopur@yahoo.com>, Ilker Birbil <sibirbil@gmail.com>`
- Installed metadata repository: `https://github.com/sibirbil/marsopt`
- Installed metadata SHA256: `838a45ab6668b7ac3fdd40ffcf44e9b09ab7d1997e5dbda72085c063b4b46414`
- Installed Windows CPython 3.13 solver binary SHA256: `0e28d21e6ced529cf1a10238b62129375626de743d2288f41962a777219f7805`
- Installed `direct_url.json` present: `False`

The local environment contains `marsopt==0.2.0`, but the public PyPI project page at `https://pypi.org/project/marsopt/` exposes `0.1.1` as its public release. The installed distribution has no `direct_url.json`, so its exact wheel download origin cannot be reconstructed from the local distribution metadata alone.

The official repository provides a reproducible source reference: commit `31af6f56c6c4801b48976ca983f0e50cfd9cf006` on `main` sets `marsopt.__version__` to `0.2.0` and has commit subject `Bump marsopt version to 0.2.0`. The repository authorship metadata names Samet Copur and Ilker Birbil. This report does not infer any additional authorship or supervisory role.

Exact official-source installation reference:

```text
pip install "marsopt @ git+https://github.com/sibirbil/marsopt.git@31af6f56c6c4801b48976ca983f0e50cfd9cf006"
```

The completed thesis tuning run used the already-installed `marsopt==0.2.0` wheel. The GitHub commit is the exact official source reference for reproduction; the local wheel and repository source are not claimed to be cryptographically identical builds.

## Key Modeling Packages

- `numpy==2.4.4`
- `pandas==3.0.2`
- `scikit-learn==1.8.0`
- `statsmodels==0.14.6`
- `xgboost==3.2.0`
- `lightgbm==4.6.0`
- `interpret==0.7.8`
- `shap==0.51.0`
- `optuna==4.9.0`
- `marsopt==0.2.0`

## Official Sources

- Public PyPI page: https://pypi.org/project/marsopt/
- Official repository: https://github.com/sibirbil/marsopt
- Exact official commit: https://github.com/sibirbil/marsopt/commit/31af6f56c6c4801b48976ca983f0e50cfd9cf006
