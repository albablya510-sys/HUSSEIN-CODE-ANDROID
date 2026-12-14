# HUSSEIN CODE — Multi-Language IDE Architecture

**Status:** Approved product direction; implementation is phased. This document is a plan, not a claim that all listed language runtimes are already bundled or working.

## Product goal

HUSSEIN CODE is to become an Android-first, multi-language development environment. It will support established programming languages through their own real parsers, compilers, interpreters, or runtimes. HCL (Hussein Code Language) remains a first-class built-in language and a distinctive feature of the product.

## Product principles

1. Never route source code for one language into another language's parser. A Python file must run on a Python runtime; JavaScript on a JavaScript runtime; HCL on the HCL engine.
2. Preserve HCL as an independent language. English spellings are its canonical international syntax; Arabic spellings remain supported aliases.
3. Prefer on-device editing and execution where technically and legally practical. Clearly identify when a toolchain requires a download, extra storage, a network connection, or a remote build service.
4. Do not claim a language is supported until the editor can identify it, the correct engine/toolchain is available, execution or compilation works, diagnostics are surfaced, and automated tests pass.
5. Keep the Android app responsive and sandbox user code with execution time, memory, file-system, and permission limits. Never execute arbitrary user code with app or server secrets.
6. Make optional language toolchains modular. Do not ship every large compiler/runtime in the base APK.

## Initial language roadmap

### Phase 1 — practical first languages
- Python: real CPython-compatible runtime or a clearly documented compatible implementation; test standard syntax and common modules.
- JavaScript: real JS engine with a documented supported language level.
- HTML, CSS, JavaScript: local Web preview, with separate HTML/CSS/JS editor modes and console diagnostics.
- SQL: embedded database sandbox for learning and local project data.

### Phase 2 — compiled and JVM languages
- C and C++: compiler toolchain, subject to Android device architecture, package size, and native toolchain feasibility.
- Java: compiler plus JVM/runtime strategy.
- Kotlin: compiler/runtime strategy, likely JVM-targeted first.

### Phase 3 — additional ecosystems
Evaluate C#, Go, Rust, PHP, Dart, Swift and other languages individually. Each requires a verified compiler/runtime, licensing review, Android compatibility, dependency strategy, and tests. Availability is not promised until those checks pass.

## Application architecture

- **Project/workspace layer:** project folders, file extensions, templates, tabs, save/open, import/export.
- **Language registry:** maps extensions and explicit user selection to a language ID, syntax mode, formatter/linter, and engine adapter.
- **Editor layer:** syntax highlighting, bracket matching, indentation, diagnostics, and language-specific templates.
- **Engine adapter interface:** validate, run, compile, cancel, collect stdout/stderr, and return structured diagnostics. Each adapter owns its own runtime/toolchain.
- **Execution manager:** asynchronous execution, cancellation, timeouts, resource quotas, output limits, and isolated temporary workspaces.
- **HCL adapter:** keeps the existing interpreter and VM separate from all external language engines.
- **Toolchain manager:** reports installed/missing runtimes, versions, storage requirements, downloads, and offline availability.

## First implementation milestone

1. Audit the actual Android project archive and identify the real editor, execution button, WebView preview, build scripts, and current HCL bridge.
2. Introduce a language registry and adapter contract without changing existing HCL behavior.
3. Add a genuine Python execution path as the first external language, with an explicit Python selection and clear errors if the runtime is unavailable.
4. Add tests proving Python source is not sent to the HCL parser and HCL source is not sent to Python.
5. Preserve the HTML preview and current HCL workflows with regression tests.
6. Produce an APK only after automated tests, Android build, and a device smoke test pass.

## Release acceptance criteria

A language is labelled **Supported** only when its adapter, runtime/toolchain, editor mode, execution/compile flow, diagnostics, version information, automated tests, and documented limitations are present. Otherwise it must be labelled **Planned**, **Experimental**, or **Preview**.

## Current known limitation

The visible installed app reported by the user is version 0.9.3. The repository's recent 0.9.7 workflow produced a successful APK artifact, but that release was a bilingual HCL conformance-test milestone, not a multi-language runtime release. Do not describe 0.9.7 as containing Python, Java, C/C++, or other external language engines.
