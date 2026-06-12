# Changelog

All notable changes to this project are documented in this file. The format is
based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this
project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] — 2026-06-13

🚀 First public release.

### Added

- `vcldrive.geometry` — `Rect` and `same_row` for position-based reasoning.
- `vcldrive.mapping` — `order_controls`, `detect_row_clusters`, and `map_by_order`
  to identify look-alike controls by relative order instead of pixel coordinates.
- `vcldrive.verify` — `verify_write`, a write-then-read-back retry loop for
  editors that commit a value only after focus loss.
- `vcldrive.dialogs` — `collect_dialog_text` and `matches_any` to recognise modal
  validation pop-ups by their text.
- `vcldrive.keys` — `Keyboard`, win32 key primitives (character-by-character
  typing that commits DevExpress numeric editors, `F4`/arrow dropdown control).
- `vcldrive.controls` — `ComboBox`, `NumericEdit`, and `Button` wrappers.
- `vcldrive.forms` — `Form`, the high-level entry point.
- `vcldrive.backends.pywinauto_backend` — a win32 backend adapter.
- Unit tests for all pure logic (geometry, mapping, verification, dialog text).
- Example: driving a DevExpress item-editor form end to end.
