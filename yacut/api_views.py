from http import HTTPStatus
from flask import jsonify, request
from yacut import app, db
from yacut.models import URLMap
import re


def create_response_error(message, status_code=HTTPStatus.BAD_REQUEST):
    """Вспомогательная функция для возврата ошибок в JSON."""
    return jsonify({'message': message}), status_code


@app.route('/api/id/', methods=['POST'])
def create_short_link():
    data = request.get_json(silent=True)

    # 1. Проверка на пустое тело запроса
    if not data:
        return create_response_error('Отсутствует тело запроса')

    # 2. Проверка обязательного поля url
    if 'url' not in data:
        return create_response_error('"url" является обязательным полем!')

    original_url = data['url']
    custom_id = data.get('custom_id')

    # 3. Если пользователь передал свой вариант
    if custom_id:
        # Меняем isalnum() на регулярное выражение (только латиница и цифры)
        if len(custom_id) > 16 or not re.match(r'^[a-zA-Z0-9]+$', custom_id):
            return create_response_error(
                'Указано недопустимое имя для короткой ссылки'
            )

        # Проверка на занятость
        if URLMap.query.filter_by(short=custom_id).first():
            return create_response_error(
                'Предложенный вариант короткой ссылки уже существует.'
            )
    else:
        # Если кастомного ID нет, генерируем
        custom_id = URLMap.get_unique_short_id()

    # 4. Сохраняем в БД
    url_map = URLMap(original=original_url, short=custom_id)
    db.session.add(url_map)
    db.session.commit()

    # 5. Возвращаем успешный ответ
    return jsonify(url_map.to_dict()), HTTPStatus.CREATED


@app.route('/api/id/<string:short_id>/', methods=['GET'])
def get_original_link(short_id):
    url_map = URLMap.query.filter_by(short=short_id).first()

    if not url_map:
        return create_response_error(
            'Указанный id не найден', HTTPStatus.NOT_FOUND
        )

    # Возвращаем только оригинальную ссылку, как требует тест
    return jsonify({'url': url_map.original}), HTTPStatus.OK