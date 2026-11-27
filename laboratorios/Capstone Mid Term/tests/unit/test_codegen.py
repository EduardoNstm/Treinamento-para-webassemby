import unittest

from mini_compiler.parser import parse
from mini_compiler.semantic import validate
from mini_compiler.codegen_x86_64_gas import generate_assembly


class CodeGenerationTests(unittest.TestCase):
    def test_emits_frame_memory_arithmetic_and_while_branches(self):
        program = parse(
            "var a=3; var b=5; var c=a+b; while(c>0){c=c-1;}"
        )
        validate(program)
        assembly = generate_assembly(program)
        for fragment in (
            ".globl mini_program",
            "movabsq $3, %rax",
            "addq %rcx, %rax",
            "subq %rcx, %rax",
            "cmpq %rcx, %rax",
            "jle .Lwhile_end_0",
            "jmp .Lwhile_start_0",
            "movq -24(%rbp), %rax",
            "ret",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, assembly)

    def test_emits_multiplication_instruction(self):
        program = parse("var x=2; var y=3; var z=x*y;")
        validate(program)
        self.assertIn("imulq %rcx, %rax", generate_assembly(program))

    def test_nested_loops_receive_distinct_labels(self):
        program = parse(
            "var x=2; var y=1; while(x>0){while(y>0){y=y-1;} x=x-1;}"
        )
        validate(program)
        assembly = generate_assembly(program)
        self.assertEqual(assembly.count(".Lwhile_start_0:"), 1)
        self.assertEqual(assembly.count(".Lwhile_start_1:"), 1)
        self.assertIn("jle .Lwhile_end_1", assembly)
        self.assertIn("jle .Lwhile_end_0", assembly)


if __name__ == "__main__":
    unittest.main()
