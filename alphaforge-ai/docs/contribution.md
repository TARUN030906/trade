# Contribution Guidelines

We welcome contributions to the AlphaForge AI Platform. Please follow these styling standards.

## Git Branch Model

- Create your branches using descriptive names: `feature/your-feature-name` or `bugfix/your-bugfit-name`.
- Direct commits to `main` are restricted. Submit a pull request (PR).

## Linting & Formatting Standards

Before checking in, ensure formatting rules are run. Pre-commit hooks check these automatically:
- **Python**: Code should match `black` layout rules and `isort` packages order.
- **Frontend**: Code should pass TypeScript checkings and matches `eslint` lint models.

Run the formatting verification scripts manually:
```bash
# Verify Python
black --check apps/api tests
isort --check-only apps/api tests
mypy --config-file pyproject.toml apps/api tests

# Run Tests
pytest
```
