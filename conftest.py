import os
import time
from datetime import datetime

import pytest

from utils import config as app_config
from utils.driver_factory import create_driver
from utils.logger import (
    ensure_reports_dirs,
    log_error,
    log_info,
    log_pass,
    log_start,
    log_step,
)

RUN_DETAILS = []

TEST_META = {
    "test_api_status_ok": {
        "id": 1,
        "type": "Baze de date",
        "label": "Disponibilitatea serviciului Books",
        "objective": "Verificarea raspunsului serviciului BookStore API",
        "steps": [
            "Trimite GET request la endpoint-ul /BookStore/v1/Books",
            "Verifica status code-ul raspunsului",
        ],
        "expected": "Cod HTTP = 200",
    },
    "test_api_books_not_empty": {
        "id": 2,
        "type": "Baze de date",
        "label": "Verificarea existentei listei de carti",
        "objective": "Confirmarea faptului ca endpoint-ul returneaza carti disponibile",
        "steps": [
            "Trimite GET request la /BookStore/v1/Books",
            "Verifica ca raspunsul contine field-ul 'books'",
            "Confirma ca lista nu este goala",
        ],
        "expected": "Minim o carte returnata",
    },
    "test_api_books_fields_valid": {
        "id": 3,
        "type": "Baze de date",
        "label": "Integritatea campurilor returnate",
        "objective": "Validarea structurii informatiilor despre carti",
        "steps": [
            "Acceseaza /BookStore/v1/Books",
            "Pentru fiecare carte verifica campurile: isbn, title, author",
        ],
        "expected": "Toate campurile obligatorii sunt completate",
    },
    "test_xss_in_search_box": {
        "id": 4,
        "type": "Securitate",
        "label": "Protectie impotriva XSS in Search Box",
        "objective": "Verificarea protectiei impotriva executarii de scripturi in campul de cautare",
        "payload": "<script>alert(1)</script>",
        "steps": [
            "Acceseaza pagina Books",
            "Introduce payload XSS in campul de cautare",
            "Verifica faptul ca nu apare alert",
        ],
        "expected": "Scriptul nu se executa si inputul ramane ca text",
    },
    "test_sql_injection_login": {
        "id": 5,
        "type": "Securitate",
        "label": "Protectie impotriva SQL Injection la Login",
        "objective": "Confirmarea respingerii incercarilor de autentificare malitioasa",
        "payload": "' OR '1'='1",
        "steps": [
            "Acceseaza pagina de Login",
            "Introduce payload SQL injection la username si parola",
            "Verifica ca autentificarea esueaza",
        ],
        "expected": "Utilizatorul ramane pe /login",
    },
    "test_books_page_loads": {
        "id": 6,
        "type": "Functionalitate",
        "label": "Incarcarea paginii Books",
        "objective": "Confirmarea incarcarii corecte a paginii principale",
        "steps": [
            "Acceseaza URL-ul https://demoqa.com/books",
            "Verifica ca pagina se incarca complet",
            "Verifica ca tabelul de carti este vizibil",
        ],
        "expected": "Pagina se incarca si lista de carti este vizibila",
    },
    "test_logo_and_header_visible": {
        "id": 7,
        "type": "Functionalitate",
        "label": "Elemente principale vizibile (logo + header)",
        "objective": "Verificarea elementelor de baza ale interfetei",
        "steps": [
            "Acceseaza pagina Books",
            "Verifica ca logo-ul este vizibil",
            "Verifica ca meniul din stanga este vizibil",
        ],
        "expected": "Logo si header sunt afisate corect",
    },
    "test_search_returns_results": {
        "id": 8,
        "type": "Functionalitate",
        "label": "Cautare cu rezultate valide",
        "objective": "Verificarea functionalitatii de cautare (rezultate pozitive)",
        "steps": [
            "Acceseaza pagina Books",
            "Introduce termenul 'Git'",
            "Verifica rezultatele",
        ],
        "expected": "Se afiseaza carti cu 'Git' in titlu",
    },
    "test_search_no_results": {
        "id": 9,
        "type": "Functionalitate",
        "label": "Cautare fara rezultate",
        "objective": "Verificarea functionalitatii de cautare pentru termen inexistent",
        "steps": [
            "Acceseaza pagina Books",
            "Introduce un termen care nu exista",
            "Verifica ca nu exista rezultate",
        ],
        "expected": "Nu exista rezultate pentru cautare",
    },
    "test_open_book_details": {
        "id": 10,
        "type": "Functionalitate",
        "label": "Accesare detalii carte",
        "objective": "Verificarea navigarii intre pagini (lista -> detalii)",
        "steps": [
            "Acceseaza pagina Books",
            "Click pe prima carte din lista",
            "Verifica ca se deschide pagina de detalii",
        ],
        "expected": "Pagina de detalii contine informatii despre carte",
    },
    "test_back_to_books_from_details": {
        "id": 11,
        "type": "Functionalitate",
        "label": "Revenire din detalii la lista",
        "objective": "Verificarea navigarii inverse (detalii -> lista)",
        "steps": [
            "Acceseaza o pagina de detalii carte",
            "Revino la lista de carti",
            "Verifica ca lista este vizibila",
        ],
        "expected": "Utilizatorul revine la pagina Books cu lista completa",
    },
    "test_login_page_accessible": {
        "id": 12,
        "type": "Functionalitate",
        "label": "Pagina Login accesibila",
        "objective": "Verificarea accesibilitatii paginii de autentificare",
        "steps": [
            "Acceseaza pagina de login",
            "Verifica ca pagina se incarca",
            "Verifica prezenta formularului de login",
        ],
        "expected": "Pagina de login este accesibila si afiseaza formularul",
    },
}

TEST_ORDER = [
    "test_api_status_ok",
    "test_api_books_not_empty",
    "test_api_books_fields_valid",
    "test_xss_in_search_box",
    "test_sql_injection_login",
    "test_books_page_loads",
    "test_logo_and_header_visible",
    "test_search_returns_results",
    "test_search_no_results",
    "test_open_book_details",
    "test_back_to_books_from_details",
    "test_login_page_accessible",
]


def pytest_configure(config):
    ensure_reports_dirs()
    log_start("Pornesc testele DemoQA Books")


def pytest_runtest_setup(item):
    item._start_time = time.time()
    log_step(f"START: {item.name}")


@pytest.fixture
def driver():
    drv = create_driver()
    yield drv
    try:
        drv.quit()
    except Exception:
        pass


def _save_screenshot(driver, test_name):
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{test_name}_{ts}.png"
    path = os.path.join(app_config.SCREENSHOTS_DIR, filename)
    driver.save_screenshot(path)
    return path


def _extract_error(call):
    if not call or not call.longrepr:
        return ""
    longrepr = str(call.longrepr)
    for line in longrepr.splitlines():
        line = line.strip()
        if line.startswith("E "):
            return line[2:].strip()
    return longrepr.splitlines()[-1].strip() if longrepr else ""


def pytest_runtest_makereport(item, call):
    if call.when != "call":
        return
    outcome = call.excinfo

    duration = 0.0
    if hasattr(item, "_start_time"):
        duration = time.time() - item._start_time

    current_url = ""
    title = ""
    if "driver" in item.fixturenames:
        driver = item.funcargs.get("driver")
        if driver:
            try:
                current_url = driver.current_url
                title = driver.title
            except Exception:
                pass

    if outcome is None:
        log_pass(f"PASS: {item.name} ({duration:.2f}s)")
        RUN_DETAILS.append(
            {
                "name": item.name,
                "status": "PASS",
                "duration": f"{duration:.2f}s",
                "url": current_url,
                "title": title,
            }
        )
        return

    error = _extract_error(call)
    if "driver" in item.fixturenames:
        driver = item.funcargs.get("driver")
        if driver:
            try:
                path = _save_screenshot(driver, item.name)
                log_error(
                    f"FAIL: {item.name} ({duration:.2f}s) | Screenshot: {path}"
                )
                RUN_DETAILS.append(
                    {
                        "name": item.name,
                        "status": "FAIL",
                        "duration": f"{duration:.2f}s",
                        "url": current_url,
                        "title": title,
                        "screenshot": path,
                        "error": error,
                    }
                )
                return
            except Exception:
                pass

    log_error(f"FAIL: {item.name} ({duration:.2f}s)")
    RUN_DETAILS.append(
        {
            "name": item.name,
            "status": "FAIL",
            "duration": f"{duration:.2f}s",
            "url": current_url,
            "title": title,
            "error": error,
        }
    )


def pytest_terminal_summary(terminalreporter, exitstatus, config):
    stats = terminalreporter.stats or {}
    passed_reports = stats.get("passed", [])
    failed_reports = stats.get("failed", [])
    skipped_reports = stats.get("skipped", [])

    passed = len(passed_reports)
    failed = len(failed_reports)
    skipped = len(skipped_reports)
    total = passed + failed + skipped

    passed_names = [rep.nodeid for rep in passed_reports]
    failed_names = [rep.nodeid for rep in failed_reports]
    skipped_names = [rep.nodeid for rep in skipped_reports]

    summary = [
        "Rezumat rulare (DemoQA Books):",
        f"Total: {total}",
        f"PASS: {passed}",
        f"FAIL: {failed}",
        f"SKIP: {skipped}",
        f"Exit status: {exitstatus}",
        "",
        "Configuratie:",
        f"BASE_URL: {app_config.BASE_URL}",
        f"HEADLESS: {app_config.HEADLESS}",
        f"WAIT: {app_config.DEFAULT_WAIT}",
        "",
        "Teste trecute:",
    ]
    summary.extend(passed_names if passed_names else ["(niciun test)"])
    summary.extend(["", "Teste esuate:"])
    summary.extend(failed_names if failed_names else ["(niciun test)"])
    summary.extend(["", "Teste sarite:"])
    summary.extend(skipped_names if skipped_names else ["(niciun test)"])

    with open(app_config.SUMMARY_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(summary))

    # Detailed per-test report
    lines = [
        "Detalii rulare (DemoQA Books):",
        f"Exit status: {exitstatus}",
        "",
    ]
    for entry in RUN_DETAILS:
        lines.append(f"Test: {entry.get('name')}")
        lines.append(f"Status: {entry.get('status')}")
        lines.append(f"Durata: {entry.get('duration')}")
        if entry.get("url"):
            lines.append(f"URL: {entry.get('url')}")
        if entry.get("title"):
            lines.append(f"Title: {entry.get('title')}")
        if entry.get("screenshot"):
            lines.append(f"Screenshot: {entry.get('screenshot')}")
        lines.append("-" * 50)

    with open(app_config.DETAIL_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    # Formal report format (requested)
    now_ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    success_pct = (passed / total * 100.0) if total else 0.0

    run_by_name = {entry["name"]: entry for entry in RUN_DETAILS}

    api_tests = [n for n in TEST_ORDER if TEST_META.get(n, {}).get("type") == "Baze de date"]
    sec_tests = [n for n in TEST_ORDER if TEST_META.get(n, {}).get("type") == "Securitate"]
    ui_tests = [n for n in TEST_ORDER if TEST_META.get(n, {}).get("type") == "Functionalitate"]

    report = [
        "✅ RAPORT DE TESTARE — DemoQA Book Store",
        "",
        "Aplicatie testata: DemoQA Books",
        f"URL: {app_config.BASE_URL}",
        "",
        f"Data executarii: {now_ts}",
        "",
        "📌 Rezumat general executie",
        "Total teste\tFunctionale UI\tAPI (Baze de date)\tSecuritate\tPASS\tFAIL",
        f"{total}\t{len(ui_tests)}\t{len(api_tests)}\t{len(sec_tests)}\t{passed}\t{failed}",
        "",
        f"Rata de succes: {success_pct:.1f}%",
    ]
    if failed == 0 and total > 0:
        report.append("Toate testele au fost executate cu succes, fara erori detectate.")
    else:
        report.append("Unele teste au esuat. Consultati sectiunile de mai jos.")
    report.append("")

    def _render_section(title, tests):
        report.append(title)
        report.append("")
        for idx, name in enumerate(tests, 1):
            meta = TEST_META.get(name, {})
            entry = run_by_name.get(name, {})
            label = meta.get("label", "")
            report.append(f"Test {idx} — {label}")
            report.append("")
            report.append(f"ID: {meta.get('id', '-')}")
            report.append("")
            report.append(f"Test: {name}")
            report.append("")
            report.append(f"Tip: {meta.get('type', 'N/A')}")
            report.append("")
            report.append(f"Durata: {entry.get('duration', '0.00s')}")
            report.append("")
            report.append(f"Obiectiv: {meta.get('objective', 'N/A')}")
            report.append("")
            payload = meta.get("payload")
            if payload:
                report.append("Payload utilizat:")
                report.append("")
                report.append(payload)
                report.append("")
            report.append("Pasi:")
            report.append("")
            steps = meta.get("steps", [])
            for step_idx, step in enumerate(steps, 1):
                report.append(f"  {step_idx}. {step}")
            report.append("")
            report.append(f"Rezultat asteptat: {meta.get('expected', 'N/A')}")
            status = entry.get("status", "SKIP")
            if status == "PASS":
                report.append("Rezultat obtinut: Test executat cu succes")
                report.append("✔ Status final: PASS")
            elif status == "FAIL":
                err = entry.get("error") or "Test esuat"
                report.append(f"Rezultat obtinut: {err}")
                report.append("✖ Status final: FAIL")
            else:
                report.append("Rezultat obtinut: Test neexecutat")
                report.append("◼ Status final: SKIP")

            if entry.get("url"):
                report.append("")
                report.append(f"URL: {entry.get('url')}")
            if entry.get("title"):
                report.append(f"Title: {entry.get('title')}")
            report.append("")
            report.append("=" * 80)
            report.append("")

    _render_section(f"✅ 1. TESTE API — BAZE DE DATE ({len(api_tests)} teste)", api_tests)
    _render_section(f"✅ 2. TESTE DE SECURITATE ({len(sec_tests)} teste)", sec_tests)
    _render_section(f"✅ 3. TESTE FUNCTIONALE UI ({len(ui_tests)} teste)", ui_tests)

    with open(app_config.REPORT_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(report))

    log_info("Rezumat salvat in fisierul de raport")
    log_info("Detalii salvate in fisierul de raport")
    log_info("Raport testare salvat in fisierul de raport")
