# Contributing to IBTools

Thank you for helping. This guide applies to every IBTools repository that has none of its own.

## Ways to help

- **Report a problem or suggest a feature** in the tool's issue tracker.
- **Test** a demo or use a tool in your ministry, and tell us what broke.
- **Write documentation** or **translate**.
- **Write code**: fix an issue or help start a planned tool.

Issue trackers are public: **don't post the names or records of people in your ministry**.

## Code

Every tool is a [Frappe](https://frappe.io/framework) app.

1. `bench get-app https://github.com/IBToolsDev/<app>`, then `pre-commit install` in the app's folder.
2. Branch from `main`, and run the tests: `bench --site <site> run-tests --app <app>`.
3. Open a pull request against `main` saying what changed and why.

Each repository follows the [IBTools standards](STANDARDS.md); a check on every pull request makes sure.

## License

Contributions are released under [MIT-0](LICENSE), like everything in IBTools.
