# DemoQA Books - Testare Automata (Selenium + pytest)

Proiect de laborator pentru testarea automata a paginii https://demoqa.com/books folosind Selenium, pytest si Page Object Model (POM).

## Structura
- `pages/` – Page Objects (POM)
- `tests/` – teste pytest (UI + API + securitate)
- `utils/` – config, driver factory, logger, helpers
- `reports/` – loguri si rapoarte de rulare
- `reports/screenshots/` – screenshot automat la fail

## Instalare
```bash
pip install -r requirements.txt
```

## Rulare
```bash
pytest -q -s
```

## Rulare cu un click (Windows)
- Dublu click pe `run_tests.bat` pentru a rula toate testele unul dupa altul.

### Optiuni utile
- `HEADLESS=1` – ruleaza headless (implicit este 0)
- `WAIT=30` – mareste timpul de asteptare explicita

Exemplu (PowerShell):
```powershell
$env:HEADLESS=1
$env:WAIT=30
pytest -q -s
```

## Output
- Log text cu timestamp in `reports/test_run_YYYYMMDD_HHMMSS.log`
- Rezumat in `reports/summary_YYYYMMDD_HHMMSS.txt`
- Detalii per test in `reports/details_YYYYMMDD_HHMMSS.txt` (durata, URL, title, screenshot)
- Raport complet in `reports/raport_testare_YYYYMMDD_HHMMSS.txt` (format structurat)
- Screenshot automat la fail in `reports/screenshots/`

## Note
- Ai nevoie de Chrome instalat + ChromeDriver pe PATH.
- Testele UI folosesc explicit waits (WebDriverWait), fara sleep.
