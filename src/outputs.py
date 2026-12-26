"""Вывод результатов парсинга в терминал и в файл."""

import csv
import datetime as dt
import logging

from prettytable import PrettyTable

from constants import (
    BASE_DIR,
    DATETIME_FORMAT,
    FILE_OUTPUT,
    PRETTY_OUTPUT,
    RESULTS_DIR,
)


def control_output(results, cli_args):
    """Управляет способом вывода результатов."""
    output_handler = OUTPUT_HANDLERS.get(cli_args.output, default_output)
    output_handler(results, cli_args)


def default_output(results, cli_args):
    """Выводит результаты в терминал построчно."""
    for row in results:
        print(*row)


def pretty_output(results, cli_args):
    """Выводит результаты в виде таблицы PrettyTable."""
    table = PrettyTable()
    table.field_names = results[0]
    table.align = 'l'
    table.add_rows(results[1:])
    print(table)


def file_output(results, cli_args):
    """Сохраняет результаты в csv-файл в директории results."""
    results_dir = BASE_DIR / RESULTS_DIR
    results_dir.mkdir(exist_ok=True)
    parser_mode = cli_args.mode
    now = dt.datetime.now()
    now_formatted = now.strftime(DATETIME_FORMAT)
    file_name = f'{parser_mode}_{now_formatted}.csv'
    file_path = results_dir / file_name
    with open(file_path, 'w', encoding='utf-8') as f:
        writer = csv.writer(f, dialect='unix')
        writer.writerows(results)
    logging.info(f'Файл с результатами был сохранён: {file_path}')


OUTPUT_HANDLERS = {
    PRETTY_OUTPUT: pretty_output,
    FILE_OUTPUT: file_output,
}
