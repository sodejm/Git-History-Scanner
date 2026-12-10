# Software bill of materials

[`sbom.cdx.json`](sbom.cdx.json) is a CycloneDX 1.6 source and direct runtime
dependency inventory. It records the source file hash, documented Python 3
runtime and GitPython 2.1.1 requirement, and the imported `prettytable` package.
There is no resolved lockfile. The inventory does not identify installed versions,
transitive dependencies, the operating system, the Git executable, or CI tooling.

Run `python3 scripts/generate_sbom.py` to regenerate the BOM and
`python3 scripts/generate_sbom.py --check` to verify it. The **SBOM freshness**
CI job checks pull requests to `master`. Source or README changes fail closed
until imports and documented requirements are reviewed and their hashes and the
inventory updated. Newly tracked files outside the documented scope also fail;
update the inventory to cover them. Stage new files before checking locally because
the check reads the Git index.
