from flask import redirect, render_template, url_for
from yacut import app
from yacut.models import URLMap


@app.route('/')
def index():
    """Главная страница (пока просто заглушка для тестов)."""
    # В будущем здесь будет рендеринг шаблона index.html
    return 'Главная страница YaCut'


@app.route('/<string:short>')
def redirect_view(short):
    """Перенаправление по короткой ссылке."""
    # Ищем ссылку в базе
    url_map = URLMap.query.filter_by(short=short).first()
    
    if url_map:
        # Если нашли — перенаправляем на оригинальный адрес
        return redirect(url_map.original)
    
    # Если нет — возвращаем 404
    return 'Ссылка не найдена', 404