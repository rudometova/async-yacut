from flask import render_template
from yacut import app, db


@app.errorhandler(404)
def page_not_found(error):
    # Пока просто вернем текст, чтобы тест прошел. 
    # Шаблон добавим, когда будем делать HTML.
    return '<h1>Страница не найдена</h1><p>Такой страницы нет.</p>', 404