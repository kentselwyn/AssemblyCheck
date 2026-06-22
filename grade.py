import csv
import subprocess
import sys
from pathlib import Path

from common import (
    SAFEGUARD_WORD,
    HEADER_PREPEND_CODE,
    HEADER_APPEND_CODE,
    RIPES_COMMAND,
    COMPILE_COMMAND,
    TEMP_S_FILENAME,
    TEMP_ELF_FILENAME,
    OUTPUT_BLACKLIST,
    OUTPUT_REPORT_FILENAME,
    OUTPUT_RESULT_DIRECTORY,
    TESTCASE_DIRECTORY,
    SUBMISSION_DIRECTORY,
    TESTCASE_PROMPT_DIRECTORY,
    TESTCASE_ANSWER_DIRECTORY,
)


BASE_DIRECTORY = Path(__file__).resolve().parent
TEMP_SOURCE = BASE_DIRECTORY / TEMP_S_FILENAME
TEMP_ELF = BASE_DIRECTORY / TEMP_ELF_FILENAME


def main():
    """Grade every submission against every paired testcase."""
    submissions = sorted(
        path
        for path in (BASE_DIRECTORY / SUBMISSION_DIRECTORY).iterdir()
        if path.is_file() and path.suffix.lower() == ".s"
    )
    prompts = sorted(
        [
            path
            for path in _testcase_directory(TESTCASE_PROMPT_DIRECTORY).iterdir()
            if path.is_file()
        ],
        key=_testcase_sort_key,
    )

    missing_answers = [
        prompt.name
        for prompt in prompts
        if not _testcase_path(TESTCASE_ANSWER_DIRECTORY, prompt.name).is_file()
    ]
    if missing_answers:
        missing = ", ".join(missing_answers)
        raise FileNotFoundError(f"Missing answer file(s) for: {missing}")

    results = []
    for submission in submissions:
        print(f"Grading {submission.name}...")
        submission_results = []
        for prompt in prompts:
            result = "CE"
            _result_path(submission.stem, prompt.name).unlink(missing_ok=True)
            try:
                create_temp_file(submission, prompt.name)
                if compile_temp_file(prompt.name):
                    result = "EE"
                    result = execute_temp_file(prompt.name, submission.stem)
            except (OSError, UnicodeError, ValueError) as error:
                print(
                    f"{submission.name} / {prompt.name}: {error}",
                    file=sys.stderr,
                )
            finally:
                clean_temp_files()

            submission_results.append(result)

        results.append((submission.stem, submission_results))

    generate_report(results, [prompt.stem for prompt in prompts])


def create_temp_file(original_file, testcase_index):
    """Create the temporary assembly source for one submission/testcase pair."""
    source = Path(original_file).read_text(encoding="utf-8")
    safeguard_position = source.find(SAFEGUARD_WORD)
    if safeguard_position < 0:
        raise ValueError(f"Safeguard word not found in {original_file}")

    prompt = _testcase_path(
        TESTCASE_PROMPT_DIRECTORY, testcase_index
    ).read_text(encoding="utf-8")
    temporary_source = (
        HEADER_PREPEND_CODE
        + prompt
        + HEADER_APPEND_CODE
        + source[safeguard_position:].replace("//", "# ")
    )
    TEMP_SOURCE.write_text(temporary_source, encoding="utf-8", newline="\n")


def compile_temp_file(testcase_index):
    """Compile the temporary source and return whether compilation succeeded."""
    command = COMPILE_COMMAND.format(src=TEMP_SOURCE, elf=TEMP_ELF)
    completed = _run_command(command)
    if completed.returncode != 0:
        _print_command_error("Compilation failed", completed)
        return False
    return True


def execute_temp_file(testcase_index, student_id):
    """Run the temporary ELF and compare its output with the expected answer."""
    command = RIPES_COMMAND.format(src=TEMP_SOURCE)
    completed = _run_command(command)
    if completed.returncode != 0:
        _print_command_error("Ripes execution failed", completed)
        return "EE"

    output = _filter_output(completed.stdout)
    _save_execution_result(student_id, testcase_index, output)
    expected = _testcase_path(
        TESTCASE_ANSWER_DIRECTORY, testcase_index
    ).read_text(encoding="utf-8")
    actual_output = _normalize_output(output)
    expected_output = _normalize_output(expected)
    return "PASS" if actual_output == expected_output else "FAIL"


def clean_temp_files():
    """Remove temporary source and ELF files if they exist."""
    for path in (TEMP_SOURCE, TEMP_ELF):
        path.unlink(missing_ok=True)


def generate_report(results, testcase_names):
    """Write grading results to the configured CSV report."""
    report_path = BASE_DIRECTORY / OUTPUT_REPORT_FILENAME
    with report_path.open("w", encoding="utf-8", newline="") as report:
        writer = csv.writer(report)
        header = [
            "Student ID",
            "Passed Testcases",
            *(f"Testcase {name}" for name in testcase_names),
        ]
        writer.writerow(header)
        writer.writerows(
            [student_id, student_results.count("PASS"), *student_results]
            for student_id, student_results in results
        )


def _testcase_directory(directory):
    return BASE_DIRECTORY / TESTCASE_DIRECTORY / directory


def _testcase_path(directory, testcase_index):
    name = str(testcase_index)
    if not Path(name).suffix:
        name += ".txt"
    return _testcase_directory(directory) / name


def _testcase_sort_key(path):
    return (0, int(path.stem)) if path.stem.isdigit() else (1, path.stem.casefold())


def _save_execution_result(student_id, testcase_index, output):
    output_directory = BASE_DIRECTORY / OUTPUT_RESULT_DIRECTORY
    output_directory.mkdir(parents=True, exist_ok=True)
    _result_path(student_id, testcase_index).write_text(
        output,
        encoding="utf-8",
        newline="",
    )


def _result_path(student_id, testcase_index):
    testcase_name = Path(str(testcase_index)).stem
    return (
        BASE_DIRECTORY
        / OUTPUT_RESULT_DIRECTORY
        / f"{student_id}_{testcase_name}.txt"
    )


def _run_command(command):
    return subprocess.run(
        command,
        cwd=BASE_DIRECTORY,
        shell=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )


def _normalize_output(output):
    return output.replace("\r\n", "\n").replace("\r", "\n").strip()


def _filter_output(output):
    for blacklisted_string in OUTPUT_BLACKLIST:
        output = output.replace(blacklisted_string, "")
    return output


def _print_command_error(message, completed):
    details = completed.stderr.strip() or completed.stdout.strip()
    print(f"{message}: {details}" if details else message, file=sys.stderr)


if __name__ == "__main__":
    main()
