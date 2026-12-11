#!/usr/bin/env python3
# Copyright (c) 2026 IBTools.org
# License: MIT-0. See LICENSE
"""Check a repository against the IBTools standards (STANDARDS.md).

    python check_standards.py [--repo OWNER/NAME] [PATH]

Prints one line per rule, marks failures as GitHub annotations when run in Actions, and exits 1 if
any rule fails. Standard library only (Python 3.11+), so it runs on a bare runner.
"""

import argparse
import os
import re
import sys
import tomllib
from pathlib import Path

# STANDARDS.md, section 3: any Frappe 16 release as the floor (an app may need a later one), below 18.
FRAPPE_RANGE = ">=16.0.0,<18.0.0"
FRAPPE_RANGE_PATTERN = re.compile(r"^>=16\.\d+\.\d+,<18\.0\.0$")

# STANDARDS.md, section 2: the text of MIT-0 after its title and copyright line.
MIT0_BODY = """
Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""
COPYRIGHT_LINE = re.compile(r"^Copyright \(c\) \d{4}(-\d{4})? IBTools\.org$", re.MULTILINE)
MIT_ATTRIBUTION_CLAUSE = "shall be included in all copies"
LICENSE_NAMES = ("LICENSE", "LICENSE.md", "LICENSE.txt", "license.txt")
REPO_NAME = re.compile(r"^[a-z0-9]+([_-][a-z0-9]+)*$")
ORG_REPO = ".github"  # the organization's own settings repository keeps GitHub's name for it


def words(text):
	return " ".join(text.replace("#", " ").split())


class Report:
	def __init__(self):
		self.failed = 0
		self.in_actions = os.environ.get("GITHUB_ACTIONS") == "true"

	def ok(self, rule, detail):
		print(f"  ok    {rule}: {detail}")

	def fail(self, rule, detail, file=None):
		self.failed += 1
		print(f"  FAIL  {rule}: {detail}")
		if self.in_actions:
			where = f" file={file}" if file else ""
			print(f"::error{where},title=IBTools standards: {rule}::{detail} (see STANDARDS.md)")

	def skip(self, rule, detail):
		print(f"  skip  {rule}: {detail}")


def check_name(report, repo):
	rule = "1 Repository name"
	name = (repo or "").rsplit("/", 1)[-1]
	if not name:
		report.skip(rule, "no repository name given (--repo OWNER/NAME)")
	elif name == ORG_REPO:
		report.ok(rule, f"{name} is the organization's settings repository")
	elif REPO_NAME.match(name):
		report.ok(rule, name)
	else:
		report.fail(rule, f"'{name}' must be lowercase letters and digits, joined by _ or -, with no dots")


def check_license(report, root):
	rule = "2 License"
	path = next((root / name for name in LICENSE_NAMES if (root / name).is_file()), None)
	if not path:
		report.fail(rule, "no LICENSE file")
		return
	text = path.read_text(encoding="utf-8", errors="replace")
	if MIT_ATTRIBUTION_CLAUSE in words(text):
		report.fail(
			rule,
			f"{path.name} keeps MIT's attribution condition ('{MIT_ATTRIBUTION_CLAUSE}'): that is MIT, not MIT-0",
			path.name,
		)
	elif words(MIT0_BODY) not in words(text):
		report.fail(rule, f"{path.name} is not the MIT-0 text", path.name)
	elif not COPYRIGHT_LINE.search(text):
		report.fail(rule, f"{path.name} needs the line 'Copyright (c) <year> IBTools.org'", path.name)
	else:
		report.ok(rule, f"{path.name} is MIT-0, copyright IBTools.org")


def check_pyproject(report, root):
	path = root / "pyproject.toml"
	if not path.is_file():
		report.skip("2 License in pyproject", "no pyproject.toml: not a Frappe app yet")
		report.skip("3 Frappe versions", "no pyproject.toml: not a Frappe app yet")
		return
	try:
		data = tomllib.loads(path.read_text(encoding="utf-8"))
	except tomllib.TOMLDecodeError as error:
		report.fail("3 Frappe versions", f"pyproject.toml does not parse: {error}", "pyproject.toml")
		return

	license_value = data.get("project", {}).get("license")
	if isinstance(license_value, dict):
		license_value = license_value.get("text")
	if license_value == "MIT-0":
		report.ok("2 License in pyproject", 'license = "MIT-0"')
	else:
		report.fail("2 License in pyproject", 'pyproject.toml needs license = "MIT-0" under [project]', "pyproject.toml")

	frappe = data.get("tool", {}).get("bench", {}).get("frappe-dependencies", {}).get("frappe")
	if frappe and FRAPPE_RANGE_PATTERN.match(frappe.replace(" ", "")):
		report.ok("3 Frappe versions", frappe)
	elif frappe:
		report.fail(
			"3 Frappe versions",
			f'frappe = "{frappe}": it must start at a Frappe 16 release and stop below 18, such as "{FRAPPE_RANGE}"',
			"pyproject.toml",
		)
	else:
		report.fail(
			"3 Frappe versions",
			f'pyproject.toml needs [tool.bench.frappe-dependencies] frappe = "{FRAPPE_RANGE}"',
			"pyproject.toml",
		)


def check_readme(report, root):
	rule = "4 README"
	path = root / "README.md"
	if not path.is_file():
		report.fail(rule, "no README.md")
	elif not re.search(r"^# \S", path.read_text(encoding="utf-8", errors="replace"), re.MULTILINE):
		report.fail(rule, "README.md needs a title: a line starting with '# '", "README.md")
	else:
		report.ok(rule, "README.md has a title")


def main(argv=None):
	parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
	parser.add_argument("path", nargs="?", default=".", help="the repository to check (default: here)")
	parser.add_argument("--repo", default=os.environ.get("GITHUB_REPOSITORY"), help="OWNER/NAME")
	args = parser.parse_args(argv)
	root = Path(args.path).resolve()

	print(f"IBTools standards: {args.repo or root.name}")
	report = Report()
	check_name(report, args.repo)
	check_license(report, root)
	check_pyproject(report, root)
	check_readme(report, root)
	print("Passed." if not report.failed else f"{report.failed} rule(s) failed. See STANDARDS.md.")
	return 1 if report.failed else 0


if __name__ == "__main__":
	sys.exit(main())
