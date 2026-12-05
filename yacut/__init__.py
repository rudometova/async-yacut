# yacut/__init__.py

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from settings import Config

# Создаем объект БД на уровне модуля (пока не привязан к приложению)
db = SQLAlchemy()


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    # Инициализируем БД с настройками приложения
    db.init_app(app)
    
    # Позже здесь будут импорты views, api_views и т.д.
    # from . import views, api_views, error_handlers
    
    return app