"""Собственные исключения проекта."""


class ParserFindTagException(Exception):
    """Вызывается, когда парсер не может найти тег."""


class ParserGetResponseException(Exception):
    """Вызывается, когда не удалось загрузить страницу."""
