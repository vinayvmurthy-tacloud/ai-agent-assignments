---
applyTo: "**/*.py"
---

# Team Python Data Standards

1. **Naming:** Use `snake_case` for all function and variable names, and `UPPER_SNAKE_CASE` for constants. Prefix data-check functions with `dq_check_`.
2. **Error Handling:** Wrap file or data-loading logic in `try ... except Exception as exc:` blocks and raise a `ValueError` with a clear context message instead of failing silently.
3. **Logging Pattern:** Always use Python's standard `logging.getLogger(__name__)` and log progress or errors using `logger.info(...)` or `logger.error(...)` (never bare `print()` statements in library functions).