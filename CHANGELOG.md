# CHANGELOG


## v1.4.0 (2026-12-22)

### Features

* feat: guard DNS deletions against incomplete route discovery ([`8d443da`](https://github.com/jovalle/external-dns/commit/8d443da8808bb62cd83dd593eaa9ec290a1a1fb3))


## v1.3.0 (2026-07-10)

### Features

* feat: add SSH tunnel support for local and direct dev ([`6351ac7`](https://github.com/jovalle/external-dns/commit/6351ac790237b330893e0c7022da8c012f922474))

* feat: add Goku provider ([`d920842`](https://github.com/jovalle/external-dns/commit/d920842fe93a5fae8eae7b974402e0a0babe3b5b))


## v1.2.1 (2026-07-09)

### Bug Fixes

* fix(github): tag images and restore latest tag ([`abef138`](https://github.com/jovalle/external-dns/commit/abef13840ee3af00ca148bcf05931f9fb0d5106c))


## v1.2.0 (2026-07-09)

### Features

* feat: add support for Technitium ([`27233d6`](https://github.com/jovalle/external-dns/commit/27233d68cc64ea48f999b4c92491d67b520a51e3))


## v1.1.0 (2026-01-05)

### Documentation

* docs: add webhook documentation and config templates

  - Document post-sync webhook feature in README
  - Add webhook env vars to reference table
  - Update .env.example with webhook section
  - Add webhook config to YAML template ([`e4817f7`](https://github.com/jovalle/external-dns/commit/e4817f7a5a8cd682d38643e99e16b5d5321da27f))

### Features

* feat(webhook): add post-sync webhook support

  - Add WebhookConfig dataclass for configuration
  - Add call_webhook function with retry logic
  - Integrate webhook calls after sync operations
  - Trigger on changes only (configurable)
  - Support HTTP Basic Auth ([`87968a3`](https://github.com/jovalle/external-dns/commit/87968a3e8d62ba7297759738501d2422e52ebed8))


## v1.0.1 (2026-01-02)

### Bug Fixes

* fix: simplify semantic-release configuration ([`a0751b8`](https://github.com/jovalle/external-dns/commit/a0751b81161fdbf14a0e9a959921660a4aa64a50))

* fix: sync ruff versions between pre-commit and dev dependencies ([`55b4aca`](https://github.com/jovalle/external-dns/commit/55b4aca5d9eba083038b3c727de244a40521ae7d))


## v1.0.0 (2026-01-01)

### Breaking

* feat!: v1.0.0 - production-ready release

BREAKING CHANGE: First stable release with complete feature set

Core Features:
- Automatic DNS sync from Traefik to AdGuard Home
- Multi-instance Traefik support with conflict resolution
- Zone classification (internal/external) for selective DNS
- Static DNS rewrites and domain exclusions
- Hot-reload configuration in watch mode

Reliability:
- 127 unit tests covering sync logic, providers, utilities
- Retry logic with exponential backoff
- Graceful degradation - daemon never crashes
- Safe deletion when instances unreachable

DevOps:
- Docker multi-arch builds (amd64, arm64)
- GitHub Actions CI/CD (lint, test, build, release)
- Semantic versioning with automated releases
- Docker Compose stack for local testing
- Integration tests validating full stack ([`fbb0ba9`](https://github.com/jovalle/external-dns/commit/fbb0ba959ae3e253e86ebf273a2d80b5256f6f3d))

### Chores

* chore: complete v1.0.0 milestone

- Created MILESTONES.md entry with stats and accomplishments
- Evolved PROJECT.md with validated requirements
- Reorganized ROADMAP.md with milestone archive link
- Created milestone archive: milestones/v1.0.0-ROADMAP.md
- Updated STATE.md ([`5d13115`](https://github.com/jovalle/external-dns/commit/5d1311508f7d0d70014c540fb0c7a16bda82726a))

### Documentation

* docs: initialize external-dns roadmap (3 phases)

Harden working prototype into production-ready daemon

Phases:
1. testing-foundation: Comprehensive test coverage for sync logic and providers
2. error-handling: Retry logic, network failure handling, JSON parsing robustness
3. documentation-release: README accuracy, configuration reference, changelog ([`19514db`](https://github.com/jovalle/external-dns/commit/19514db6b8248793e5dc90de8b377c32e7daef97))

* docs: initialize external-dns

Sync Traefik routes to AdGuard Home DNS automatically.

Creates PROJECT.md with requirements and constraints. ([`db83de2`](https://github.com/jovalle/external-dns/commit/db83de2375f8a91eb8911469561634589daab815))

* docs: map existing codebase

- STACK.md - Technologies and dependencies
- ARCHITECTURE.md - System design and patterns
- STRUCTURE.md - Directory layout
- CONVENTIONS.md - Code style and patterns
- TESTING.md - Test structure
- INTEGRATIONS.md - External services
- CONCERNS.md - Technical debt and issues ([`370d846`](https://github.com/jovalle/external-dns/commit/370d846e5c70e69a2b83cc28fe3e1dda57b119e5))

### Features

* feat(03-01): complete documentation with env var reference, changelog, and contributing guide

- Added Environment Variables Reference table to README (18 variables documented)
- Populated CHANGELOG.md with Keep a Changelog format covering Phase 1-2 accomplishments
- Enhanced CONTRIBUTING.md with Testing section and Local Development Stack instructions ([`6eedfec`](https://github.com/jovalle/external-dns/commit/6eedfecb7c1d5c31eb196e94afbfdb2df38da75a))

* feat(02-03): graceful degradation and comprehensive error logging

- Improve provider factory error messages with supported providers list
- Add HTTP status codes to all AdGuard provider error messages
- Enhanced sync_once error context with URL and HTTP status codes
- Add watch loop catch-all exception handler for daemon resilience
- Add periodic health check logging every 10 cycles
- Add 6 new tests (2 error message quality + 4 graceful degradation) ([`fe0be21`](https://github.com/jovalle/external-dns/commit/fe0be21c4310ef574ed71a3a6c9c62b78692cd20))

* feat(02-02): retry logic with exponential backoff for transient failures

- Add retry_with_backoff() utility function with configurable params
- Wrap AdGuard test_connection, get_records, add_record, delete_record
- Wrap Traefik get_routes with retry logic
- Add 10 new tests (6 utility + 4 provider retry tests) ([`492fc48`](https://github.com/jovalle/external-dns/commit/492fc48b7ccf6a239eb924d3e9a828f703a178f9))

* feat(02-01): JSON parsing robustness for AdGuard and Traefik providers

- Add JSONDecodeError handling to both providers
- Use safe .get() with type validation in AdGuard get_records()
- Validate routers list type in Traefik get_routes()
- Skip malformed records with warning/debug logs instead of crashing
- Add 6 new tests for JSON error scenarios (3 per provider) ([`0f3f4ae`](https://github.com/jovalle/external-dns/commit/0f3f4aea27e3592b6353b063fb643889fe8aabe9))

* feat(01-03): 19 utility tests plus integration test documentation

- Expanded test_utils.py: static rewrites, exclude patterns, boolean parsing, config file finding
- Enhanced test_docker_stack.py with docstrings, helper functions, scenario docs
- Phase 1: Testing Foundation complete (99 tests passing) ([`49efb92`](https://github.com/jovalle/external-dns/commit/49efb9209d3944e75773951758760c3444362701))

* feat(01-02): 51 unit tests for AdGuard, Traefik, and StateStore providers

- AdGuard Home provider: 14 tests covering connection, CRUD, authentication
- Traefik provider: 26 tests covering instance loading, route discovery, filtering, zones
- StateStore: 11 tests covering load/save operations, atomic writes, default state ([`b2c0c12`](https://github.com/jovalle/external-dns/commit/b2c0c12d65d07b85aa1e22a15670ab8f98ff81eb))

* feat(01-01): 20 unit tests for ExternalDNSSyncer reconciliation logic

- Mock DNS/proxy providers with in-memory storage and call tracking
- Tests for CRUD operations, multi-instance scenarios, domain filtering
- Zone handling, static rewrites, and edge cases covered
- All tests pass with existing make lint/test pipeline ([`a8b6ad6`](https://github.com/jovalle/external-dns/commit/a8b6ad6f084e3750b25cdd933efd2b82cef2e630))

### Unknown

* Initial commit ([`a627eac`](https://github.com/jovalle/external-dns/commit/a627eaccbb230057a9e33114176220af16dfd9cb))
