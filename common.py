# Safeguard word
SAFEGUARD_WORD = "# Start your coding below, don't change anything upper except testing different testcase"

# Replacement
HEADER_PREPEND_CODE = \
r"""
.data
.align 4

str: .asciz "\n"


"""
HEADER_APPEND_CODE = \
r"""


.text
.global _start
# Start your coding below, don't change anything upper except testing different testcase
"""

# Temporary file names
TEMP_S_FILENAME = "temp.s"
TEMP_ELF_FILENAME = "temp.elf"

# Output report name
OUTPUT_REPORT_FILENAME = "report.csv"
OUTPUT_RESULT_DIRECTORY = "result"

# Output blacklist
OUTPUT_BLACKLIST = \
[
    "Program exited with code: 0",
]


# Submission directory
SUBMISSION_DIRECTORY = "submission"

# Testcase directory
TESTCASE_DIRECTORY = "testcases"
TESTCASE_PROMPT_DIRECTORY = "prompt"
TESTCASE_ANSWER_DIRECTORY = "answer"

# Compile command
COMPILE_COMMAND = "..\\riscv64-unknown-elf-toolchain-10.2.0-2020.12.8-x86_64-w64-mingw32\\riscv64-unknown-elf-toolchain-10.2.0-2020.12.8-x86_64-w64-mingw32\\bin\\riscv64-unknown-elf-gcc.exe -march=rv64im -mabi=lp64 -s -static -nostdlib -o {elf} {src}"

# Ripes command
RIPES_COMMAND = "..\\Ripes-v2.2.6-win-x86_64\\Ripes.exe --mode cli --src {src} -t asm --proc RV64_5S --isaexts M,C --timeout 5000"