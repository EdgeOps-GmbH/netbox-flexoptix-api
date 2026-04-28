# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] - 2026-01-01

### Added
- Initial release.
- `FlexoptixSerial` cache model persisting Flexoptix API payloads per serial.
- `flexoptix_serial` custom field auto-registered on `dcim.cable` and
  `dcim.module` via migration.
- Side-panel template extension on cable and module detail pages showing
  enriched Flexoptix metadata.
- `EVENTS_PIPELINE` handler that, on cable save, populates `length` and
  `color` from the Flexoptix payload.
- Dashboard view (staff-only) reporting API connection status.
- `refresh_flexoptix` management command and per-object refresh action.
- Token caching via Django cache; serial caching via DB.
- Typed exceptions in `flexoptix_api.client` for callers.
