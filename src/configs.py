"""Конфигурация аргументов командной строки и логирования."""

import argparse
import logging
from logging.handlers import RotatingFileHandler

from constants import (
    DT_FORMAT,
    FILE_OUTPUT,
    LOG_DIR,
    LOG_FILE,
    LOG_FORMAT,
    PRETTY_OUTPUT,
)


def configure_argument_parser(available_modes):
    """Создаёт парсер аргументов командной строки."""
    parser = argparse.ArgumentParser(
        description='Парсер документации Python'
    )
    parser.add_argument(
        'mode',
        choices=available_modes,
        help='Режимы работы парсера'
    )
    parser.add_argument(
        '-c',
        '--clear-cache',
        action='store_true',
        help='Очистка кеша'
    )
    parser.add_argument(
        '-o',
        '--output',
        choices=(PRETTY_OUTPUT, FILE_OUTPUT),
        help='Дополнительные способы вывода данных'
    )
    return parser


def configure_logging():
    """Настраивает логирование в файл с ротацией и в терминал."""
    LOG_DIR.mkdir(exist_ok=True)
    rotating_handler = RotatingFileHandler(
        LOG_FILE, maxBytes=10 ** 6, backupCount=5, encoding='utf-8'
    )
    logging.basicConfig(
        datefmt=DT_FORMAT,
        format=LOG_FORMAT,
        level=logging.INFO,
        handlers=(rotating_handler, logging.StreamHandler())
    )
