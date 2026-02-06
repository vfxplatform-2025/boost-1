# boost 1.85.0 (Major v1)

VFX Platform 2025 compatible build package for boost.

## Package Information

- **Package Name**: boost
- **Version**: 1.85.0
- **Major Version**: 1
- **Repository**: vfxplatform-2025/boost-1
- **Description**: Boost C++ Libraries

## Build Instructions

```bash
rez-build -i
```

## Package Structure

```
boost/
├── 1.85.0/
│   ├── package.py      # Rez package configuration
│   ├── rezbuild.py     # Build script
│   ├── get_source.sh   # Source download script (if applicable)
│   └── README.md       # This file
```

## Installation

When built with `install` target, installs to: `/core/Linux/APPZ/packages/boost/1.85.0`

## Version Strategy

This repository contains **Major Version 1** of boost. Different major versions are maintained in separate repositories:

- Major v1: `vfxplatform-2025/boost-1`

## VFX Platform 2025

This package is part of the VFX Platform 2025 initiative, ensuring compatibility across the VFX industry standard software stack.
