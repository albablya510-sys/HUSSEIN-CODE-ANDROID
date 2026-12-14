# HCL Language Reference — Baseline 0.9.0

> Status: source-derived baseline specification. This document records behavior present in the archived runtime; it does not define unimplemented future features.

## 1. Identity and implementation

HCL (Hussein Code Language) is a custom Arabic/English scripting language implemented by the Hussein Code project. The current interpreter is implemented in Python in `hussein.py`. `compile_source()` parses source into an internal syntax tree; it is **not** a native machine-code compiler. The experimental stack virtual machine in `hussein_vm.py` compiles the supported syntax-tree subset into bytecode.

The interpreter and VM are separate execution engines and are not yet feature-identical.

## 2. Source format and lexical rules

- Source is Unicode text; Arabic identifiers and strings are accepted.
- A program is a sequence of statements, normally one statement per line.
- Indentation is not the block delimiter. Blocks end with the keyword `نهاية` / `end`.
- A colon `:` follows the header of a block statement.
- Comments begin with `#` and continue to the end of the line.
- Both single-quoted and double-quoted strings are accepted with Python-style literal escapes.
- Decimal and integer numeric literals are accepted.
- Arabic comma `،` is accepted as an argument/list separator.
- Maximum source size in the interpreter front-end: 2 MB.

## 3. Keywords and aliases

| Meaning | Arabic spellings | English spellings |
|---|---|---|
| Print | `اطبع` | `print` |
| Conditional | `إذا`, `اذا` | `if` |
| Alternative branch | `وإلا`, `والا` | `else` |
| While loop | `طالما` | `while` |
| For-each loop | `لكل` | `for` |
| Iterable separator | `في` | `in` |
| Function definition | `دالة` | `function`, `def` |
| Return | `ارجع`, `أرجع` | `return` |
| End block | `نهاية` | `end` |
| True | `صحيح` | `true` |
| False | `خطأ`, `خطا` | `false` |
| Null-like value | `لاشيء` | `none`, `null` |
| Logical AND | `و` | `and` |
| Logical OR | `أو`, `او` | `or` |
| Logical NOT | `ليس` | `not` |
| Break | `اكسر`, `كسر` | `break` |
| Continue | `استمر` | `continue` |

## 4. Statements and syntax

### Output

```hcl
اطبع "مرحبا"
اطبع(اسم, 25)
print("Hello", 25)
```

### Variables and assignment

```hcl
الاسم = "حسين"
العمر = 46
النتيجة = العمر + 4
```

Variables are dynamically assigned; there are no declaration keywords or static type annotations in this baseline.

### Conditions

```hcl
إذا العمر >= 18:
    اطبع("بالغ")
وإلا:
    اطبع("غير بالغ")
نهاية
```

The `وإلا` branch is optional.

### While loop

```hcl
عداد = 0
طالما عداد < 3:
    اطبع(عداد)
    عداد = عداد + 1
نهاية
```

### For-each loop

```hcl
لكل عنصر في [10, 20, 30]:
    اطبع(عنصر)
نهاية
```

The interpreter accepts lists, strings, and tuples as iterables. The VM accepts lists and strings in its iterator instruction.

### Functions

```hcl
دالة مربع(عدد):
    ارجع عدد * عدد
نهاية

اطبع(مربع(5))
```

A function may omit `ارجع`; it then returns the null-like value. Nested function definitions are not supported by the VM compiler.

### Loop control

```hcl
لكل رقم في [1, 2, 3, 4]:
    إذا رقم == 2:
        استمر
    نهاية
    إذا رقم == 4:
        اكسر
    نهاية
    اطبع(رقم)
نهاية
```

`اكسر` and `استمر` are valid only inside loops. `ارجع` is valid only inside a function.

## 5. Values and collections

The current runtime uses these value categories:

- Integers and floating-point numbers
- Strings
- Booleans
- Lists
- Null-like value (`لاشيء` / `none`)

List literals and indexing are supported:

```hcl
الأرقام = [4, 8, 12]
اطبع(الأرقام[0])
الأرقام[1] = 9
```

Negative indexing is covered by the VM tests. Indexed assignment is limited to list values.

## 6. Operators

| Group | Operators |
|---|---|
| Arithmetic | `+`, `-`, `*`, `/`, `//`, `%`, `**` |
| Comparison | `==`, `!=`, `<`, `<=`, `>`, `>=` |
| Logical | `و` / `and`, `أو` / `or`, `ليس` / `not` |
| Unary numeric | unary `+`, unary `-` |
| Grouping and access | `()`, function calls, list/string indexing `[]` |

The parser defines precedence from low to high as OR, AND, comparisons, addition/subtraction, multiplication/division/modulo, exponentiation, then call/index postfix operations. Exponentiation is parsed right-associatively.

## 7. Built-in functions

### Interpreter built-ins

The interpreter defines these names and aliases:

- Length: `طول`, `length`, `len`
- Type: `نوع`, `type`
- String conversion: `نص`, `str`
- Numeric conversion: `عدد`, `number`, `int`, `float`
- Boolean conversion: `bool`
- Range/list generation: `مدى`, `range`
- Input: `اقرأ`, `input`
- Absolute value: `مطلق`, `abs`
- Rounding: `تقريب`, `round`
- Maximum: `أكبر`, `اكبر`, `max`
- Minimum: `أصغر`, `اصغر`, `min`
- Sum: `مجموع`, `sum`

### VM built-ins and known differences

The VM implements the listed built-ins except `اقرأ` / `input`. Its numeric conversion and some validation paths are not identical to the interpreter. For example, the interpreter rejects Boolean input to its numeric conversion helper, while the VM's `عدد` path currently converts a Boolean to an integer. These differences must be resolved or explicitly specified before claiming parity.

## 8. Scope and execution safeguards

- Global variables are stored in the global environment.
- Function calls create local environments; functions can read globals.
- Assignment writes to the current local environment; the interpreter does not implement a global/nonlocal declaration statement.
- The interpreter and VM enforce execution-step, call-depth, output-size, integer-size, text-size, and list-size limits.
- Division by zero and invalid operations are normalized to language runtime errors.
- The lexer and parser attach line and column information to tokens and syntax errors. Runtime errors generally do not yet retain source spans.

## 9. VM bytecode baseline

The VM is a stack machine. Its bytecode currently includes instructions such as:

- Constants and variables: `CONST`, `LOAD`, `STORE`
- Stack/list operations: `POP`, `BUILD_LIST`, `INDEX`, `STORE_INDEX`
- Calls: `CALL_USER`, `CALL_BUILTIN`
- Iteration: `ITER_INIT`, `ITER_NEXT`
- Operations: `UNARY`, `BINARY`
- Output and control flow: `PRINT`, `JUMP`, `JFALSE`, `JFALSE_KEEP`, `JTRUE_KEEP`
- Function/program termination: `RETURN`, `HALT`

The VM validates instruction operands and performs stack verification before execution.

## 10. Current limitations — do not assume these features exist

The inspected baseline does not establish support for classes, modules/imports, packages, exception-handling syntax, dictionaries/maps, sets, user-defined types, asynchronous execution, native compilation, or a mature standard library. These are not part of this 0.9.0 baseline specification.

The VM is a supported subset of the interpreter, not a fully equivalent second implementation. The differential test suite currently checks a small set of shared programs; broader parity testing is required.

## 11. Verified test baseline

At the time of this audit, GitHub Actions successfully ran:

- Python syntax compilation for the interpreter, VM, and Android bridge.
- The existing unit-test suite: **121 tests passed**.

This confirms the existing tests pass; it does not prove complete language correctness or full interpreter/VM equivalence.
