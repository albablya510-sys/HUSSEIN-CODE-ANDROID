from pathlib import Path

ROOT = Path("hcl92/rev6work")
VM = ROOT / "app/src/main/python/hussein_vm.py"
TESTS = ROOT / "test_vm.py"
GRADLE = ROOT / "app/build.gradle"

source = VM.read_text(encoding="utf-8")
old = """            elif name in ('عدد','number'):
                arity(1)
                if isinstance(args[0],bool): result=int(args[0])
                else: result=float(args[0]) if isinstance(args[0],str) and '.' in args[0] else int(args[0])
            elif name in ('int',): arity(1); result=int(args[0])
            elif name in ('float',): arity(1); result=float(args[0])
"""
new = """            elif name in ('عدد','number','int','float'):
                arity(1)
                value = args[0]
                if isinstance(value, bool):
                    raise RuntimeHusseinError('لا يمكن تحويل قيمة منطقية إلى عدد بهذه الدالة')
                if isinstance(value, (int, float)):
                    numeric = value
                elif isinstance(value, str):
                    numeric = float(value) if '.' in value else int(value)
                else:
                    raise RuntimeHusseinError(f'لا يمكن تحويل {value!r} إلى عدد')
                if isinstance(numeric, float) and not math.isfinite(numeric):
                    raise RuntimeHusseinError('العدد خارج النطاق المسموح')
                if name in ('int',):
                    result = int(numeric)
                elif name in ('float',):
                    result = float(numeric)
                else:
                    result = numeric
"""
assert old in source, "VM numeric conversion block not found; refusing a blind patch"
source = source.replace(old, new, 1)
VM.write_text(source, encoding="utf-8")

tests = TESTS.read_text(encoding="utf-8")
addition = """

class NumericConversionParityTests(unittest.TestCase):
    def run_engine(self, engine, source):
        output = []
        runner = engine(output=lambda *items: output.append(items))
        if engine is VirtualMachine:
            runner.run(compile_bytecode(source))
        else:
            runner.run(source)
        return output

    def test_number_preserves_fractional_numeric_input(self):
        from hussein import Interpreter
        self.assertEqual(self.run_engine(Interpreter, 'اطبع(عدد(2.5))'), [(2.5,)])
        self.assertEqual(self.run_engine(VirtualMachine, 'اطبع(عدد(2.5))'), [(2.5,)])

    def test_number_accepts_decimal_string(self):
        from hussein import Interpreter
        expected = [(2.5,)]
        self.assertEqual(self.run_engine(Interpreter, 'اطبع(عدد("2.5"))'), expected)
        self.assertEqual(self.run_engine(VirtualMachine, 'اطبع(عدد("2.5"))'), expected)

    def test_numeric_conversions_reject_boolean_values_consistently(self):
        from hussein import Interpreter
        for function in ("عدد", "number", "int", "float"):
            source = f"اطبع({function}(صحيح))"
            for engine in (Interpreter, VirtualMachine):
                with self.subTest(function=function, engine=engine.__name__):
                    with self.assertRaises(RuntimeHusseinError):
                        self.run_engine(engine, source)
"""
if "class NumericConversionParityTests" not in tests:
    tests += addition
TESTS.write_text(tests, encoding="utf-8")

gradle = GRADLE.read_text(encoding="utf-8")
if "versionName '0.9.5'" in gradle:
    GRADLE.write_text(gradle.replace("versionName '0.9.5'", "versionName '0.9.6'", 1), encoding="utf-8")
print("Applied HCL 0.9.6 VM numeric conversion parity fix and regression tests")
