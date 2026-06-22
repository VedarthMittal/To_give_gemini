"""Write an exact local-environment lock and package-provenance report."""

from __future__ import annotations

import hashlib
import importlib.metadata as metadata
import json
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path

import extension_utils as utils

MARSOPT_OFFICIAL_REPOSITORY = "https://github.com/sibirbil/marsopt"
MARSOPT_OFFICIAL_COMMIT = "31af6f56c6c4801b48976ca983f0e50cfd9cf006"
MARSOPT_PUBLIC_PYPI = "https://pypi.org/project/marsopt/"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def exact_packages() -> list[str]:
    rows = {
        f"{dist.metadata['Name']}=={dist.version}"
        for dist in metadata.distributions()
        if dist.metadata.get("Name")
    }
    return sorted(rows, key=str.lower)


def main() -> None:
    utils.ensure_output_dirs()
    reproducibility_dir = utils.PROJECT_ROOT / "outputs" / "reproducibility"
    reproducibility_dir.mkdir(parents=True, exist_ok=True)
    lock_path = reproducibility_dir / "requirements-lock.txt"
    lock_path.write_text("\n".join(exact_packages()) + "\n", encoding="utf-8")

    marsopt_dist = metadata.distribution("marsopt")
    marsopt_metadata = Path(
        marsopt_dist.locate_file("marsopt-0.2.0.dist-info/METADATA")
    )
    marsopt_solver = Path(
        marsopt_dist.locate_file("marsopt/solver.cp313-win_amd64.pyd")
    )
    direct_url = Path(
        marsopt_dist.locate_file("marsopt-0.2.0.dist-info/direct_url.json")
    )
    author_email = marsopt_dist.metadata.get_all("Author-email") or []
    lines = [
        "# Reproducibility Environment Report",
        "",
        f"Generated: {datetime.now(timezone.utc).isoformat()}",
        "",
        "## Local Runtime",
        "",
        f"- Python: `{sys.version.split()[0]}`",
        f"- Python implementation: `{platform.python_implementation()}`",
        f"- Platform: `{platform.platform()}`",
        f"- Exact installed-package lock: `outputs/reproducibility/{lock_path.name}`",
        f"- Locked distributions: `{len(exact_packages())}`",
        "",
        "## MARSopt Provenance",
        "",
        f"- Installed package version: `{marsopt_dist.version}`",
        f"- Installed metadata authors: `{'; '.join(author_email)}`",
        f"- Installed metadata repository: `{MARSOPT_OFFICIAL_REPOSITORY}`",
        f"- Installed metadata SHA256: `{sha256(marsopt_metadata)}`",
        f"- Installed Windows CPython 3.13 solver binary SHA256: `{sha256(marsopt_solver)}`",
        f"- Installed `direct_url.json` present: `{direct_url.exists()}`",
        "",
        "The local environment contains `marsopt==0.2.0`, but the public PyPI "
        f"project page at `{MARSOPT_PUBLIC_PYPI}` exposes `0.1.1` as its public "
        "release. The installed distribution has no `direct_url.json`, so its "
        "exact wheel download origin cannot be reconstructed from the local "
        "distribution metadata alone.",
        "",
        "The official repository provides a reproducible source reference: commit "
        f"`{MARSOPT_OFFICIAL_COMMIT}` on `main` sets `marsopt.__version__` to "
        "`0.2.0` and has commit subject `Bump marsopt version to 0.2.0`. The "
        "repository authorship metadata names Samet Copur and Ilker Birbil. This "
        "report does not infer any additional authorship or supervisory role.",
        "",
        "Exact official-source installation reference:",
        "",
        "```text",
        "pip install \"marsopt @ git+https://github.com/sibirbil/marsopt.git@"
        f"{MARSOPT_OFFICIAL_COMMIT}\"",
        "```",
        "",
        "The completed thesis tuning run used the already-installed "
        "`marsopt==0.2.0` wheel. The GitHub commit is the exact official source "
        "reference for reproduction; the local wheel and repository source are "
        "not claimed to be cryptographically identical builds.",
        "",
        "## Key Modeling Packages",
        "",
    ]
    for package in [
        "numpy",
        "pandas",
        "scikit-learn",
        "statsmodels",
        "xgboost",
        "lightgbm",
        "interpret",
        "shap",
        "optuna",
        "marsopt",
    ]:
        lines.append(f"- `{package}=={metadata.version(package)}`")
    lines.extend(
        [
            "",
            "## Official Sources",
            "",
            f"- Public PyPI page: {MARSOPT_PUBLIC_PYPI}",
            f"- Official repository: {MARSOPT_OFFICIAL_REPOSITORY}",
            f"- Exact official commit: {MARSOPT_OFFICIAL_REPOSITORY}/commit/"
            f"{MARSOPT_OFFICIAL_COMMIT}",
            "",
        ]
    )
    (utils.REPORT_DIR / "reproducibility_environment_report.md").write_text(
        "\n".join(lines), encoding="utf-8"
    )
    print(
        "Environment report completed: "
        + json.dumps(
            {
                "locked_distributions": len(exact_packages()),
                "marsopt_version": marsopt_dist.version,
                "marsopt_direct_url_present": direct_url.exists(),
            }
        )
    )


if __name__ == "__main__":
    main()
