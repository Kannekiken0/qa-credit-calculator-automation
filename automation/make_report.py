"""Запускает тесты и формирует Markdown-отчёт по данным проекта."""

import json
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path


AUTOMATION_DIR = Path(__file__).resolve().parent
DATA_FILE = AUTOMATION_DIR / "data.json"
REPORT_FILE = AUTOMATION_DIR / "report.md"


def main():
    with DATA_FILE.open(encoding="utf-8") as data_file:
        project_data = json.load(data_file)

    with tempfile.TemporaryDirectory() as temp_dir:
        junit_file = Path(temp_dir) / "pytest-results.xml"
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "pytest",
                "-q",
                f"--junitxml={junit_file}",
            ],
            cwd=AUTOMATION_DIR,
            capture_output=True,
            text=True,
            check=False,
        )
        if not junit_file.exists():
            raise RuntimeError(
                "pytest не создал JUnit XML; вывод:\n"
                f"{result.stdout}\n{result.stderr}"
            )
        test_results = ET.parse(junit_file).getroot()

    test_cases = list(test_results.iter("testcase"))
    tests = len(test_cases)
    failures = sum(case.find("failure") is not None for case in test_cases)
    errors = sum(case.find("error") is not None for case in test_cases)
    skipped = sum(case.find("skipped") is not None for case in test_cases)
    passed = tests - failures - errors - skipped
    status = "Успешно" if result.returncode == 0 else "Есть ошибки"
    pytest_output = (result.stdout + result.stderr).strip()
    details = (
        f"```text\n{pytest_output}\n```"
        if result.returncode != 0
        else f"`{passed} passed, {failures} failed, {errors} errors, {skipped} skipped`"
    )

    report = f"""# Отчёт по тестированию

**Проект:** {project_data["project"]}<br>
**Сформирован (UTC):** {datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")}<br>
**Статус прогона:** {status}

## Параметры калькулятора

| Параметр | Значение |
|---|---:|
| Сумма кредита | {project_data["amount_min"]:,}–{project_data["amount_max"]:,} |
| Годовая ставка | {project_data["annual_rate_percent"]}% |
| Порог комиссии | {project_data["additional_fee_threshold"]:,} |
| Ставка комиссии | {project_data["additional_fee_rate_percent"]}% |
| Правило комиссии | {project_data["fee_rule"]} |

## Результаты автоматизации

| Всего | Успешно | Ошибки | Не пройдены | Пропущены |
|---:|---:|---:|---:|---:|
| {tests} | {passed} | {errors} | {failures} | {skipped} |

## Краткий вывод pytest

{details}
"""
    REPORT_FILE.write_text(report, encoding="utf-8")
    print(f"Отчёт сформирован: {REPORT_FILE.name}")
    print(f"Статус: {status}; успешно: {passed}/{tests}.")
    if result.returncode != 0:
        raise SystemExit(result.returncode)


if __name__ == "__main__":
    main()
