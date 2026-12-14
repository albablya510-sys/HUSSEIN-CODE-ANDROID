# HCL Core Restoration Plan

## Product identity

HUSSEIN CODE is first and foremost the development environment for **HCL (Hussein Code Language)**. HTML5 preview and Android APK packaging are supporting targets; they must not replace work on the language itself.

## Verified repository baseline

The current Android build workflow extracts `HUSSEIN_CODE_0.9.3_WEB_PREVIEW_SOURCE.zip` into `hcl92/rev6work`. It then runs these language-runtime modules and the project's unit tests:

- `app/src/main/python/hussein.py`
- `app/src/main/python/hussein_vm.py`
- `app/src/main/python/android_bridge.py`

The workflow currently compiles those modules with `py_compile` and runs `python -m unittest -q`. The 0.9.4 and 0.9.5 patches add HTML5 preview and touch-preview behavior around the Android application.

## Restoration rule

Do not add another product studio or media-generation feature until the HCL core has a documented language contract and automated tests. Preserve the existing HTML5 and APK workflows as secondary capabilities.

## Required engineering sequence

1. **Baseline audit:** inspect the lexer/parser or command dispatcher, runtime, VM, Android bridge, and all existing tests. Record actual implemented syntax and behavior; do not infer features from UI labels or promotional examples.
2. **Language specification:** document tokens, grammar, values and types, variables, expressions, control flow, functions, scope, errors, built-ins, and Arabic/English keyword aliases. Every documented feature must map to implementation and tests.
3. **Runtime correctness:** add focused tests for valid programs, invalid syntax, runtime errors, Unicode/Arabic identifiers and strings, deterministic output, and parity between interpreter and VM where both claim support.
4. **VM contract:** define bytecode/instruction format, stack or register behavior, variable storage, call/return behavior, and error reporting. Keep VM behavior testable independently from Android UI.
5. **Developer experience:** add syntax highlighting, diagnostics with line/column locations, examples, and a standard library only after the language contract is stable.
6. **Build and release:** run the complete regression suite and Android build; publish a new APK only after the checks pass.

## Acceptance criteria for the HCL core

- A minimal HCL program runs and produces the expected output.
- Arabic and English forms documented by the specification behave consistently.
- Variables, expressions, conditions, loops, and functions are covered only if implemented and tested.
- Syntax and runtime failures report useful source locations.
- Interpreter and VM results match for the supported common subset.
- Existing HTML5 preview and APK build remain regression-tested as separate features.

## Scope guard

The next code change must be based on the baseline audit of the archived source. Do not invent a new grammar, silently change existing syntax, or claim HCL is a mature independent language until these acceptance criteria are demonstrated.
