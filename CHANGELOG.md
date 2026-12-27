# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- Initial project structure
- BLE client for iFit equipment
- FTMS relay functionality
- CLI interface for device interaction
- Monitor and discovery modes
- Windows setup guide

### Changed

- FTMS relay advertises the PC name on Windows instead of renaming the Bluetooth adapter

### Fixed

- Missing `pysetupdi` dependency that prevented the FTMS relay from loading on Windows
- `UnicodeEncodeError` when redirecting CLI output on Windows
- Activation-code interception dropped the final BLE chunk, truncating the captured code on all platforms
- `monitor` showed `N/A` for the default Incline column because it looked up results by the header label instead of the requested characteristic
- User Guide examples that passed an activation code to `get` and `monitor`, which take no code
- User Guide `Mode` values were wrong (`0=stopped, 1=running`); documented the real modes and the belt start/stop sequence (tested on a ProForm 505 CST), and corrected the User Guide and CLI help examples
