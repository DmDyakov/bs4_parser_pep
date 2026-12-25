"""Парсер документации Python: режимы работы и точка входа."""

import logging
import re
from collections import Counter
from urllib.parse import urljoin

import requests_cache
from bs4 import BeautifulSoup
from tqdm import tqdm

from configs import configure_argument_parser, configure_logging
from constants import BASE_DIR, EXPECTED_STATUS, MAIN_DOC_URL, PEP_DOC_URL
from exceptions import ParserFindTagException
from outputs import control_output
from utils import find_tag, get_response


def whats_new(session):
    """Собирает ссылки на статьи о нововведениях и их описание."""
    whats_new_url = urljoin(MAIN_DOC_URL, 'whatsnew/')
    response = get_response(session, whats_new_url)
    if response is None:
        return
    soup = BeautifulSoup(response.text, features='lxml')
    main_div = find_tag(
        soup, 'section', attrs={'id': 'what-s-new-in-python'}
    )
    div_with_ul = find_tag(
        main_div, 'div', attrs={'class': 'toctree-wrapper'}
    )
    sections_by_python = div_with_ul.find_all(
        'li', attrs={'class': 'toctree-l1'}
    )
    results = [('Ссылка на статью', 'Заголовок', 'Редактор, автор')]
    for section in tqdm(sections_by_python):
        version_a_tag = find_tag(section, 'a')
        href = version_a_tag['href']
        version_link = urljoin(whats_new_url, href)
        response = get_response(session, version_link)
        if response is None:
            continue
        soup = BeautifulSoup(response.text, features='lxml')
        h1 = find_tag(soup, 'h1')
        dl = find_tag(soup, 'dl')
        dl_text = dl.text.replace('\n', ' ')
        results.append((version_link, h1.text, dl_text))
    return results


def latest_versions(session):
    """Собирает ссылки, версии и статусы документации Python."""
    response = get_response(session, MAIN_DOC_URL)
    if response is None:
        return
    soup = BeautifulSoup(response.text, features='lxml')
    sidebar = find_tag(
        soup, 'div', attrs={'class': 'sphinxsidebarwrapper'}
    )
    ul_tags = sidebar.find_all('ul')
    for ul in ul_tags:
        if 'All versions' in ul.text:
            a_tags = ul.find_all('a')
            break
    else:
        raise Exception('Не найден список c версиями Python')
    results = [('Ссылка на документацию', 'Версия', 'Статус')]
    pattern = r'Python (?P<version>\d\.\d+) \((?P<status>.*)\)'
    for a_tag in a_tags:
        link = a_tag['href']
        text_match = re.search(pattern, a_tag.text)
        if text_match is not None:
            version, status = text_match.groups()
        else:
            version, status = a_tag.text, ''
        results.append((link, version, status))
    return results


def download(session):
    """Скачивает архив с документацией Python в директорию downloads."""
    downloads_url = urljoin(MAIN_DOC_URL, 'download.html')
    response = get_response(session, downloads_url)
    if response is None:
        return
    soup = BeautifulSoup(response.text, features='lxml')
    main_tag = find_tag(soup, 'table', attrs={'class': 'docutils'})
    archive_tag = main_tag.find(
        'a', attrs={'href': re.compile(r'pdf-a4\.zip$')}
    )
    if archive_tag is None:
        archive_tag = main_tag.find(
            'a', attrs={'href': re.compile(r'[.]zip$')}
        )
    if archive_tag is None:
        error_msg = 'Не найдена ссылка на архив документации'
        logging.error(error_msg, stack_info=True)
        raise ParserFindTagException(error_msg)
    archive_url = urljoin(downloads_url, archive_tag['href'])
    filename = archive_url.split('/')[-1]
    downloads_dir = BASE_DIR / 'downloads'
    downloads_dir.mkdir(exist_ok=True)
    archive_path = downloads_dir / filename
    response = session.get(archive_url)
    with open(archive_path, 'wb') as file:
        file.write(response.content)
    logging.info(f'Архив был загружен и сохранён: {archive_path}')


def get_pep_links(soup):
    """Собирает ссылки на PEP и статусы из общей таблицы."""
    category_section = find_tag(
        soup, 'section', attrs={'id': 'index-by-category'}
    )
    pep_links = []
    for row in category_section.find_all('tr'):
        first_column = row.find('td')
        link_tag = row.find('a', attrs={'class': 'pep'})
        if first_column is None or link_tag is None:
            continue
        if 'pep-0000' in link_tag['href']:
            continue
        preview_status = first_column.text[1:]
        link = urljoin(PEP_DOC_URL, link_tag['href'])
        pep_links.append((link, preview_status))
    return pep_links


def get_pep_status(soup):
    """Возвращает статус PEP со страницы документа."""
    description_list = find_tag(soup, 'dl', attrs={'class': 'rfc2822'})
    for dt_tag in description_list.find_all('dt'):
        if dt_tag.text.strip().startswith('Status'):
            dd_tag = dt_tag.find_next_sibling('dd')
            if dd_tag is not None:
                return dd_tag.text.strip()
    error_msg = 'Не найден статус документа PEP'
    logging.error(error_msg, stack_info=True)
    raise ParserFindTagException(error_msg)


def pep(session):
    """Считает количество PEP в каждом статусе и сверяет статусы."""
    response = get_response(session, PEP_DOC_URL)
    if response is None:
        return
    soup = BeautifulSoup(response.text, features='lxml')
    pep_links = get_pep_links(soup)
    statuses = Counter()
    mismatched = []
    for link, preview_status in tqdm(pep_links):
        response = get_response(session, link)
        if response is None:
            continue
        soup = BeautifulSoup(response.text, features='lxml')
        status = get_pep_status(soup)
        expected_statuses = EXPECTED_STATUS.get(preview_status, ())
        if status not in expected_statuses:
            mismatched.append(
                f'{link}\n'
                f'Статус в карточке: {status}\n'
                f'Ожидаемые статусы: {list(expected_statuses)}'
            )
        statuses[status] += 1
    if mismatched:
        logging.info('Несовпадающие статусы:\n' + '\n'.join(mismatched))
    results = [('Статус', 'Количество')]
    results.extend(statuses.most_common())
    results.append(('Total', sum(statuses.values())))
    return results


MODE_TO_FUNCTION = {
    'whats-new': whats_new,
    'latest-versions': latest_versions,
    'download': download,
    'pep': pep,
}


def main():
    """Точка входа: настраивает логи и запускает выбранный режим."""
    configure_logging()
    logging.info('Парсер запущен!')
    arg_parser = configure_argument_parser(MODE_TO_FUNCTION.keys())
    args = arg_parser.parse_args()
    logging.info(f'Аргументы командной строки: {args}')
    session = requests_cache.CachedSession()
    if args.clear_cache:
        session.cache.clear()
    parser_mode = args.mode
    results = MODE_TO_FUNCTION[parser_mode](session)
    if results is not None:
        control_output(results, args)
    logging.info('Парсер завершил работу.')


if __name__ == '__main__':
    main()
