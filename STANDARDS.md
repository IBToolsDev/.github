# IBTools standards

The rules every IBTools repository follows. **Checked** rules are enforced by the [standards check](#the-standards-check).
To change a rule, open an issue here first.

## 1. Repositories

- In the IBToolsDev organization, public, default branch `main`.
- Named after the app: lowercase letters and digits joined by `_` or `-`, **no dots** (`bench get-app` cuts a
  name at its first dot). **Checked.**

## 2. License

- MIT-0 in a file named `LICENSE`, with the line `Copyright (c) <year> IBTools.org`. **Checked.**
- Not plain MIT: it adds "shall be included in all copies", the attribution requirement MIT-0 removes. **Checked.**
- Frappe apps also set `license = "MIT-0"` in `pyproject.toml`. **Checked.**

## 3. Frappe versions

```toml
[tool.bench.frappe-dependencies]
frappe = ">=16.0.0,<18.0.0"
```

Frappe 16 and 17. An app may raise the floor to a later 16 release; the ceiling stays `<18.0.0`. **Checked.**

## 4. README

Logo, the app's name as the title (**checked**), one line on what it is for; then what it does, status,
install, docs and demo, license.

## 5. Tooling

Start apps with `bench new-app` and keep its pre-commit, lint and CI files. Add the standards check.

## 6. Website

Every tool has a record on the [IBTools website](https://github.com/IBToolsDev/ibtools_website), which links
only to docs, demos and install pages that exist.

## The standards check

Add `.github/workflows/standards.yml` to a repository:

```yaml
name: Standards
on:
  push:
    branches: [main]
  pull_request:
jobs:
  standards:
    uses: IBToolsDev/.github/.github/workflows/standards.yml@main
```

Run it locally: `python scripts/check_standards.py --repo IBToolsDev/<name> path/to/repo`
