"""Вспомогательные функции загрузки страниц и поиска тегов."""

from bs4 import BeautifulSoup
from requests import RequestException

from exceptions import ParserFindTagException, ParserGetResponseException


def get_response(session, url, encoding='utf-8'):
    """Загружает страницу и возвращает ответ или бросает исключение."""
    try:
        response = session.get(url)
        response.encoding = encoding
        return response
    except RequestException as err:
        raise ParserGetResponseException(
            f'Возникла ошибка при загрузке страницы {url}'
        ) from err


def get_soup(session, url, encoding='utf-8', parser='lxml'):
    """Загружает страницу и возвращает разобранное DOM-дерево."""
    response = get_response(session, url, encoding)
    return BeautifulSoup(response.text, features=parser)


def find_tag(soup, tag, attrs=None):
    """Ищет тег в «супе» и выбрасывает исключение, если он не найден."""
    searched_tag = soup.find(tag, attrs=(attrs or {}))
    if searched_tag is None:
        error_msg = f'Не найден тег {tag} {attrs}'
        raise ParserFindTagException(error_msg)
    return searched_tag
