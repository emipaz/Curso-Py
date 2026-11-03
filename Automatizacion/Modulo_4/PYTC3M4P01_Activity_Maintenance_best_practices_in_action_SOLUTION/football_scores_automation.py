import argparse
import datetime
import logging
import os
import time
from pathlib import Path

import openpyxl
import requests
import schedule
from dotenv import load_dotenv
from plyer import notification


APP_DIR = Path(__file__).resolve().parent
API_URL = "https://api.football-data.org/v4/matches"
EXCEL_FILE = APP_DIR / "sports_data.xlsx"
LOG_FILE = APP_DIR / "automation.log"


def configure_logging():
    logger = logging.getLogger("football_scores")
    logger.setLevel(logging.DEBUG)
    logger.propagate = False

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)
    file_handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)

    logger.addHandler(console_handler)
    logger.addHandler(file_handler)
    return logger


def fetch_scores(api_key, logger):
    response = requests.get(
        API_URL,
        headers={"X-Auth-Token": api_key},
        timeout=15,
    )
    response.raise_for_status()
    data = response.json()
    matches = data.get("matches") if isinstance(data, dict) else None

    if not isinstance(matches, list):
        raise ValueError("La respuesta de la API no contiene una lista 'matches'.")

    results = []
    for match in matches[:5]:
        home = (match.get("homeTeam") or {}).get("name", "Home team")
        away = (match.get("awayTeam") or {}).get("name", "Away team")
        full_time = ((match.get("score") or {}).get("fullTime") or {})
        home_score = full_time.get("home")
        away_score = full_time.get("away")

        if home_score is None or away_score is None:
            score = match.get("status", "score unavailable")
            display = f"{home} vs {away} ({score})"
        else:
            score = f"{home_score} - {away_score}"
            display = f"{home} {score} {away}"

        results.append(
            {
                "home_team": home,
                "score": score,
                "away_team": away,
                "display": display,
            }
        )

    logger.debug("La API devolvio %s partidos para mostrar.", len(results))
    return results


def record_to_excel(matches, logger):
    if not matches:
        logger.info("No hay partidos para guardar.")
        return

    try:
        workbook = openpyxl.load_workbook(EXCEL_FILE)
        sheet = workbook.active
        if sheet.max_row == 1 and sheet["A1"].value is None:
            sheet.append(["Home Team", "Score", "Away Team", "Date"])
    except FileNotFoundError:
        workbook = openpyxl.Workbook()
        sheet = workbook.active
        sheet.append(["Home Team", "Score", "Away Team", "Date"])

    today = datetime.date.today().isoformat()
    for match in matches:
        sheet.append(
            [
                match["home_team"],
                match["score"],
                match["away_team"],
                today,
            ]
        )

    workbook.save(EXCEL_FILE)
    logger.info("Se guardaron %s partidos en %s.", len(matches), EXCEL_FILE.name)


def run_automation(api_key, logger):
    logger.info("Consultando resultados de Football-data.org.")
    matches = fetch_scores(api_key, logger)

    if matches:
        message = "\n".join(match["display"] for match in matches)
        for match in matches:
            logger.info("Resultado: %s", match["display"])
    else:
        message = "No hay partidos disponibles en este momento."
        logger.info(message)

    record_to_excel(matches, logger)
    notification.notify(
        title="Actualizacion de resultados deportivos",
        message=message,
        timeout=10,
    )
    logger.info("Se solicito una notificacion de escritorio.")


def main():
    parser = argparse.ArgumentParser(
        description="Consulta partidos, los muestra, los guarda y genera un log."
    )
    parser.add_argument(
        "--schedule",
        action="store_true",
        help="mantiene el programa activo y ejecuta la tarea diariamente a las 08:00",
    )
    args = parser.parse_args()

    logger = configure_logging()
    load_dotenv()
    api_key = os.getenv("FOOTBALL_API_KEY")
    if not api_key:
        logger.critical(
            "Falta FOOTBALL_API_KEY. Configurala en el archivo .env del proyecto."
        )
        return 1

    if not args.schedule:
        try:
            run_automation(api_key, logger)
        except Exception:
            logger.exception("La ejecucion de la automatizacion fallo.")
            return 1
        return 0

    def scheduled_run():
        try:
            run_automation(api_key, logger)
        except Exception:
            logger.exception("Fallo una ejecucion programada.")

    schedule.every().day.at("08:00").do(scheduled_run)
    logger.info("Tarea programada para ejecutarse diariamente a las 08:00.")
    try:
        while True:
            schedule.run_pending()
            time.sleep(1)
    except KeyboardInterrupt:
        logger.info("Programacion detenida por el usuario.")
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
