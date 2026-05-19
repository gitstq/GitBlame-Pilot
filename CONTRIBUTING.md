# Contributing to GitBlame-Pilot

Thank you for your interest in contributing to GitBlame-Pilot! 🎉

## 🛠️ Development Setup

1. Clone the repository:
   ```bash
   git clone https://github.com/gitstq/GitBlame-Pilot.git
   cd GitBlame-Pilot
   ```

2. Install in development mode:
   ```bash
   pip install -e .
   ```

3. Run tests:
   ```bash
   python -m pytest tests/
   ```

## 📋 Contribution Guidelines

### Code Style
- Follow PEP 8 conventions
- Use meaningful variable and function names
- Add docstrings to all public functions and classes
- Keep functions focused and under 50 lines when possible

### Commit Messages
Follow [Conventional Commits](https://www.conventionalcommits.org/):
- `feat:` New features
- `fix:` Bug fixes
- `docs:` Documentation changes
- `refactor:` Code refactoring
- `test:` Test additions/changes
- `chore:` Maintenance tasks

### Pull Request Process
1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes with conventional commit messages
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Issue Reporting
When reporting issues, please include:
- Python version
- Operating system
- Git version
- Steps to reproduce
- Expected vs actual behavior
- Error messages or stack traces

## 📜 License

By contributing, you agree that your contributions will be licensed under the MIT License.
