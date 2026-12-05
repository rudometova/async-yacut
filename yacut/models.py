import random
import string
from datetime import datetime

from flask import url_for
from yacut import db

# Символы для генерации (буквы + цифры)
CHARS = string.ascii_letters + string.digits


class URLMap(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    original = db.Column(db.Text, nullable=False)
    short = db.Column(db.String(16), unique=True, nullable=False)
    timestamp = db.Column(db.DateTime, index=True, default=datetime.utcnow)

    def to_dict(self):
        return dict(
            url=self.original,
            short_link=url_for(
                'redirect_view', short=self.short, _external=True)
        )

    @staticmethod
    def get_unique_short_id():
        """Генерирует уникальный короткий ID длиной 6 символов."""
        while True:
            short_id = ''.join(random.choices(CHARS, k=6))
            if not URLMap.query.filter_by(short=short_id).first():
                return short_id