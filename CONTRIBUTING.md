# Contributing to StashMind

First off, thank you for considering contributing to StashMind! It's people like you that make StashMind such a great tool.

## 🌟 Ways to Contribute

- **Report bugs** - Use the [issue tracker](https://github.com/gitstq/StashMind/issues)
- **Suggest features** - We're always looking for new ideas
- **Submit pull requests** - Fix bugs or add new features
- **Improve documentation** - Help make our docs clearer
- **Spread the word** - Star the repo, share with friends

## 🐛 Reporting Bugs

Before submitting a bug report, please:

1. **Check existing issues** - Your bug might already be reported
2. **Use the latest version** - The bug might already be fixed
3. **Collect information**:
   - Python version (`python --version`)
   - Git version (`git --version`)
   - Operating system
   - Steps to reproduce
   - Expected vs actual behavior

## 💡 Suggesting Features

Feature requests are welcome! Please:

1. **Check existing issues** - Your idea might already be suggested
2. **Be specific** - Describe the feature in detail
3. **Explain the use case** - Why would this be useful?
4. **Consider the scope** - Keep it focused and achievable

## 🔧 Development Setup

### Prerequisites

- Python 3.8 or higher
- Git
- A code editor (VS Code, PyCharm, etc.)

### Setup Steps

```bash
# Fork and clone the repository
git clone https://github.com/YOUR_USERNAME/StashMind.git
cd StashMind

# Create a virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install development dependencies
pip install -e ".[dev]"

# Run tests
pytest tests/

# Run linting
black --check stashmind/
isort --check stashmind/
flake8 stashmind/
mypy stashmind/
```

## 📝 Commit Convention

We follow [Conventional Commits](https://www.conventionalcommits.org/):

```
<type>(<scope>): <description>

[optional body]

[optional footer]
```

### Types

- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, etc.)
- `refactor`: Code refactoring
- `perf`: Performance improvements
- `test`: Adding or modifying tests
- `chore`: Maintenance tasks

### Examples

```
feat(search): add fuzzy search support
fix(core): handle empty stash list correctly
docs(readme): update installation instructions
test(models): add tests for StashEntry serialization
```

## 🔀 Pull Request Process

1. **Create a branch** from `main`:
   ```bash
   git checkout -b feature/amazing-feature
   ```

2. **Make your changes** following our code style

3. **Add tests** for new functionality

4. **Update documentation** if needed

5. **Commit your changes**:
   ```bash
   git commit -m 'feat: add amazing feature'
   ```

6. **Push to your fork**:
   ```bash
   git push origin feature/amazing-feature
   ```

7. **Open a Pull Request** on GitHub

### PR Checklist

- [ ] Code follows the project's style guidelines
- [ ] Tests pass locally
- [ ] New tests added for new functionality
- [ ] Documentation updated if needed
- [ ] Commit messages follow convention
- [ ] PR description clearly describes changes

## 📚 Code Style

- **Formatting**: We use [Black](https://black.readthedocs.io/) with line length 100
- **Imports**: We use [isort](https://pycqa.github.io/isort/) with Black profile
- **Type hints**: All functions should have type hints
- **Docstrings**: Use Google-style docstrings

### Example

```python
def search_stashes(
    self,
    query: str,
    fields: Optional[List[str]] = None,
) -> SearchResult:
    """
    Search stashes by query.
    
    Args:
        query: Search query string.
        fields: Fields to search in (message, branch, tags).
    
    Returns:
        SearchResult object with matching entries.
    
    Raises:
        ValueError: If query is empty.
    """
    if not query:
        raise ValueError("Query cannot be empty")
    # Implementation...
```

## 🏗️ Project Structure

```
StashMind/
├── stashmind/           # Main package
│   ├── __init__.py     # Package initialization
│   ├── cli.py          # Command-line interface
│   ├── core.py         # Core functionality
│   ├── models.py       # Data models
│   └── tui.py          # Terminal UI
├── tests/              # Test suite
├── docs/               # Documentation
├── pyproject.toml      # Project configuration
└── README.md           # Project readme
```

## 📋 Code of Conduct

### Our Pledge

We pledge to make participation in our project a harassment-free experience for everyone, regardless of age, body size, disability, ethnicity, gender identity and expression, level of experience, nationality, personal appearance, race, religion, or sexual identity and orientation.

### Our Standards

**Positive behavior includes:**
- Using welcoming and inclusive language
- Being respectful of differing viewpoints
- Gracefully accepting constructive criticism
- Focusing on what is best for the community
- Showing empathy towards other community members

**Unacceptable behavior includes:**
- Trolling, insulting comments, and personal attacks
- Public or private harassment
- Publishing others' private information without permission
- Other conduct which could reasonably be considered inappropriate

## 📧 Contact

- **Issues**: [GitHub Issues](https://github.com/gitstq/StashMind/issues)
- **Discussions**: [GitHub Discussions](https://github.com/gitstq/StashMind/discussions)

---

Thank you for contributing! 🎉
