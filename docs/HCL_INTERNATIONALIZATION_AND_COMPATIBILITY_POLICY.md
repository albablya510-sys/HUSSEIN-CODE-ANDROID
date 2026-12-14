# HCL Internationalization and Compatibility Policy

**Status:** Design decision for the next HCL language evolution. This document does not claim that the policy has already been implemented in the interpreter, VM, editor, or Android application.

## 1. Goal

HCL (Hussein Code Language) should be approachable to Arabic-speaking learners while remaining familiar to developers who use mainstream programming languages internationally.

The language will have one semantic model and one runtime. Arabic and English are alternate source-language spellings, not separate languages or separate execution engines.

## 2. Canonical syntax policy

- English spellings are the canonical spellings used in the international reference grammar, technical documentation, examples for international audiences, and future interoperability materials.
- Existing Arabic spellings remain first-class supported aliases. They must not be deprecated merely to make the language look international.
- Where a keyword has both spellings, both spellings must compile to the same token or syntax-tree operation.
- New core keywords should normally receive an English canonical spelling and an Arabic alias in the same change, with tests for both.
- Built-in functions should follow the same policy: documented English canonical name plus stable Arabic alias where practical.
- Error codes and machine-readable diagnostics should be language-neutral; the editor may render their human-readable messages in Arabic or English.

## 3. Compatibility with existing HCL programs

The current baseline already accepts a number of Arabic and English keyword pairs. The next implementation must preserve all currently documented forms, including Arabic identifiers and strings.

No existing source form may be removed or silently reinterpreted. Any future breaking syntax change requires:
1. a versioned language specification,
2. a migration note and compatibility rationale,
3. regression tests for old and new forms,
4. an explicit language-version or migration strategy before release.

## 4. Identifiers, strings, and source encoding

- Source files use UTF-8.
- Unicode text remains supported in identifiers and string literals, including Arabic.
- English identifiers are recommended in international examples and shared libraries for maximum familiarity with existing tooling.
- Arabic identifiers remain valid and are an intentional accessibility feature.
- Identifier normalization, bidi controls, confusable characters, and mixed-script security must be reviewed before claiming production-grade Unicode identifier safety. Do not silently normalize identifiers until behavior is specified and tested.

## 5. One semantic contract

Equivalent Arabic and English programs must have the same:
- parse structure,
- values and types,
- evaluation order,
- scope behavior,
- runtime errors,
- output and side effects.

The interpreter and VM must also agree for every feature they both claim to support. A feature is not considered language-stable until tests cover its documented behavior.

## 6. Example: equivalent source forms

Canonical English form:

```hcl
name = "Hussein"
age = 46

if age >= 18:
    print(name)
end
```

Arabic alias form:

```hcl
الاسم = "حسين"
العمر = 46

إذا العمر >= 18:
    اطبع(الاسم)
نهاية
```

These examples express the same basic operation. They are specification examples, not evidence of any new parser or editor feature.

## 7. International release requirements

Before describing HCL as internationally ready, the project should provide:
- a versioned language specification in Arabic and English,
- a conformance test suite for the grammar and runtime,
- documented standard-library APIs and compatibility guarantees,
- a stable command-line or embedding interface,
- reproducible builds and release artifacts,
- security review for Unicode handling and runtime limits,
- public contribution guidelines and issue tracking,
- independent users and maintainers beyond the original author.

Formal standardization is a later step. Publishing a language or obtaining a repository release does not itself constitute ISO, ECMA, or other standards-body approval.

## 8. Implementation sequence

1. Freeze and test the current 0.9.6 behavior as the compatibility baseline.
2. Build a keyword and built-in alias inventory directly from the lexer/parser and runtime source.
3. Add paired conformance tests for every existing Arabic/English alias.
4. Add interpreter-versus-VM differential tests for the shared subset.
5. Update the language specification and examples in both languages.
6. Only then extend editor assistance, syntax highlighting, diagnostics, and tooling.
7. Release the next version only after the full automated suite and Android build pass.

## 9. Release gate

A release must not claim that English is canonical in the implementation until the parser, tests, editor, and docs demonstrate that contract. Until then, this document records the intended direction only.
