from flask_wtf import FlaskForm
from flask_wtf.file import FileAllowed, MultipleFileField
from wtforms import StringField, SubmitField, URLField
from wtforms.validators import DataRequired, Length, Optional, Regexp, URL


class URLForm(FlaskForm):
    original_link = URLField(
        'Длинная ссылка',
        validators=[
            DataRequired(message='Обязательное поле'),
            URL(message='Введите корректную ссылку')
        ]
    )
    custom_id = StringField(
        'Ваш вариант короткой ссылки',
        validators=[
            Optional(),
            Length(max=16, message='Длина не должна превышать 16 символов'),
            Regexp(
                r'^[a-zA-Z0-9]+$',
                message='Укажите только латинские буквы и цифры'
            )
        ]
    )
    submit = SubmitField('Создать')


class FileForm(FlaskForm):
    files = MultipleFileField(
        'Выберите файлы',
        validators=[
            DataRequired(message='Выберите хотя бы один файл'),
            FileAllowed(['jpg', 'jpeg', 'png', 'gif', 'bmp'], 
                        message='Разрешены только изображения!')
        ]
    )
    submit = SubmitField('Загрузить')