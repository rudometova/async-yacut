import re
from http import HTTPStatus
from flask import jsonify, request
from yacut import app, db
from yacut.constants import MAX_SHORT_ID_LENGTH, SHORT_ID_REGEX
from yacut.models import URLMap


def create_response_error(message, status_code=HTTPStatus.BAD_REQUEST):
    return jsonify({'message': message}), status_code


@app.route('/api/id/', methods=['POST'])
def create_short_link():
    data = request.get_json(silent=True)
    if not data:
        return create_response_error('Отсутствует тело запроса')
    if 'url' not in data:
        return create_response_error('"url" является обязательным полем!')
    original_url = data['url']
    custom_id = data.get('custom_id')

    if custom_id:
        if (
            len(custom_id) > MAX_SHORT_ID_LENGTH
            or not re.match(SHORT_ID_REGEX, custom_id)
        ):
            return create_response_error(
                'Указано недопустимое имя для короткой ссылки'
            )
        if URLMap.get_by_short_id(custom_id):
            return create_response_error(
                'Предложенный вариант короткой ссылки уже существует.'
            )
    else:
        custom_id = URLMap.get_unique_short_id()

    url_map = URLMap(original=original_url, short=custom_id)
    db.session.add(url_map)
    db.session.commit()
    return jsonify(url_map.to_dict()), HTTPStatus.CREATED


@app.route('/api/id/<string:short_id>/', methods=['GET'])
def get_original_link(short_id):
    url_map = URLMap.get_by_short_id(short_id)
    if not url_map:
        return create_response_error(
            'Указанный id не найден', HTTPStatus.NOT_FOUND
        )
    return jsonify({'url': url_map.original}), HTTPStatus.OK