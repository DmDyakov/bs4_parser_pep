# Проект парсинга pep

Парсер документации Python с интерфейсом командной строки. Собирает
информацию со страниц документации Python и сохраняет результаты
в терминал или в csv-файл.

## Режимы работы

- `whats-new` — собирает ссылки на статьи о нововведениях в Python,
  их заголовки и справочную информацию (авторов и редакторов).
- `latest-versions` — собирает статусы версий Python и ссылки
  на документацию.
- `download` — скачивает архив с актуальной документацией Python
  в формате PDF A4 в директорию `src/downloads/`.
- `pep` — парсит данные обо всех документах PEP с https://peps.python.org/,
  сверяет статус PEP на странице документа со статусом в общей таблице,
  подсчитывает количество PEP в каждом статусе и сохраняет сводку
  в csv-файл.

## Аргументы командной строки

```
usage: main.py [-h] [-c] [-o {pretty,file}]
               {whats-new,latest-versions,download,pep}

Парсер документации Python

positional arguments:
  {whats-new,latest-versions,download,pep}
                        Режимы работы парсера

options:
  -h, --help            show this help message and exit
  -c, --clear-cache     Очистка кеша
  -o {pretty,file}, --output {pretty,file}
                        Дополнительные способы вывода данных
```

- `-c/--clear-cache` — очищает кэш запросов (`requests-cache`).
- `-o/--output pretty` — выводит результат в виде таблицы `PrettyTable`.
- `-o/--output file` — сохраняет результат в csv-файл в директорию
  `src/results/` с именем `<режим>_<дата>_<время>.csv`.

## Технологии

- Python 3
- `requests`, `requests-cache` — загрузка и кэширование веб-страниц
- `beautifulsoup4`, `lxml` — разбор HTML
- `tqdm` — прогресс-бар
- `prettytable` — вывод таблиц в терминал
- `argparse`, `logging` — аргументы командной строки и логирование

## Запуск

1. Создайте и активируйте виртуальное окружение:

   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

2. Установите зависимости:

   ```bash
   pip install -r requirements.txt
   ```

3. Перейдите в директорию `src` и запустите парсер в нужном режиме:

   ```bash
   cd src
   python main.py pep
   ```

## Структура проекта

```
bs4_parser_pep
 ├── src/
 │   ├── configs.py      # аргументы командной строки и настройка логирования
 │   ├── constants.py    # константы проекта
 │   ├── exceptions.py   # собственные исключения
 │   ├── main.py         # режимы работы парсера и точка входа
 │   ├── outputs.py      # вывод результатов
 │   ├── utils.py        # вспомогательные функции загрузки и поиска тегов
 │   └── results/        # csv-файлы с результатами парсинга
 └── tests/              # тесты проекта
```

## Запуск тестов

```bash
pytest
```

