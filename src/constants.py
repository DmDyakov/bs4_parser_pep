"""Константы проекта парсера документации Python."""

from pathlib import Path

# Адреса страниц документации Python.
MAIN_DOC_URL = 'https://docs.python.org/3/'
PEP_DOC_URL = 'https://peps.python.org/'

# Пути к директориям и файлам проекта.
BASE_DIR = Path(__file__).parent
LOG_DIR = BASE_DIR / 'logs'
LOG_FILE = LOG_DIR / 'parser.log'
RESULTS_DIR = 'results'
DOWNLOADS_DIR = 'downloads'

# Форматы даты и времени.
DATETIME_FORMAT = '%Y-%m-%d_%H-%M-%S'
LOG_FORMAT = '"%(asctime)s - [%(levelname)s] - %(message)s"'
DT_FORMAT = '%d.%m.%Y %H:%M:%S'

# Ожидаемые статусы PEP по букве статуса в общей таблице.
EXPECTED_STATUS = {
    'A': ('Active', 'Accepted'),
    'D': ('Deferred',),
    'F': ('Final',),
    'P': ('Provisional',),
    'R': ('Rejected',),
    'S': ('Superseded',),
    'W': ('Withdrawn',),
    '': ('Draft', 'Active'),
}

# Способы вывода результатов парсинга.
PRETTY_OUTPUT = 'pretty'
FILE_OUTPUT = 'file'
