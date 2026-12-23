# IBTools organization settings

GitHub uses this repository for the [IBToolsDev](https://github.com/IBToolsDev) organization as a whole.

| File | What it does |
| --- | --- |
| [`profile/README.md`](profile/README.md) | The front page of the organization on GitHub, with its banner in `profile/images` |
| [`STANDARDS.md`](STANDARDS.md) | The rules every IBTools repository follows |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | How to help; shown for every repository that has no guide of its own |
| [`.github/workflows/standards.yml`](.github/workflows/standards.yml) | The shared check that enforces the standards |
| [`scripts/check_standards.py`](scripts/check_standards.py) | What that check runs |

The badges on the front page update by themselves. A tool's status comes from
[`tools.json`](https://github.com/IBToolsDev/ibtools_website/blob/main/ibtools_website/data/tools.json) in the
website's repository, so change it there. A new tool needs a row in `profile/README.md`.

Ideas for what else belongs here, and proposed changes to the standards, go in this repository's issues.

Released under [MIT No Attribution (MIT-0)](LICENSE).
