---
name: Numerical conformance report
about: Compare a machine or backend against the public synthetic reference
title: "Conformance on "
---

Follow docs/conformance.md. Include only synthetic data. Remove paths, hostnames, serial numbers, credentials and identifiers.

- Scorer commit and exact command
- CPU or GPU model, RAM, OS, driver and runtime versions
- PyTorch device and any non-default numerical settings
- JSON results from two runs, or a sanitized error
- Any difference between runs
