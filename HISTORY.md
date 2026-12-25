# History

## 1.0.0 (2026-12-25)

**Breaking changes**

* Bump the minimum `redis-py` version from 5.x to `>=8.2.1`.
* Drop support for Python < 3.11.

**Changes**

* Migrate the build and dev workflow from tox to uv (`pyproject.toml`, `uv.lock`, poethepoet tasks).
* Add a lint pipeline (ruff + mypy + pyright) and bring the codebase in line with redis-py 8.x typing, including removing stale `# type: ignore` comments.
* Reach 100% test coverage (including branch coverage) and enforce it via `coverage.fail_under = 100`.
* Replace the five per-version test tasks with a single parameterized `poe test-python` task.
* Reposition the project in the READMEs: an honest "lightweight convention layer over redis-py" that documents what it can and cannot abstract across standalone, sentinel and cluster deployments.
* Fill in the PyPI metadata (`description`, `keywords`).

## 0.3.0 (2025-03-23)

* Restructure the project.
* Fix `SortedSet.block_pop`.
* Fix `test_sorted_set` and `test_string`.
* Adopt ruff formatting and mypy checks.

## 0.1.2 (2023-06-11)

* Fix: `get_rdb` default name is `DEFAULT_NAME`.

## 0.1.1 (2023-06-11)

* Fix: package includes the tests folder.

## 0.1.0 (2023-06-11)

* Initial release: `RedisClientFactory` (standalone / sentinel / cluster), object-style structures (`String`, `List`, `Set`, `Hash`, `SortedSet`, `HyperLogLog`), `Script`, `Publisher`/`Subscriber`, `ControlPanel`, with 100% test coverage.
