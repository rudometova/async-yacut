# yacut/views.py

from flask import flash, redirect, render_template, url_for
from yacut import app, db
from yacut.forms import URLForm, FileForm
from yacut.models import URLMap
# Импортируем нашу асинхронную функцию для работы с Яндекс.Диском
from yacut.yandex_disk import upload_files_to_disk


@app.route('/', methods=['GET', 'POST'])
def index():
    """Главная страница: создание коротких ссылок."""
    form = URLForm()

    if form.validate_on_submit():
        original_link = form.original_link.data
        custom_id = form.custom_id.data

        # Если пользователь ввел свой ID
        if custom_id:
            # Проверяем, не занят ли он (или не равен ли 'files')
            if (
                custom_id == 'files'
                or URLMap.query.filter_by(short=custom_id).first()
            ):
                flash('Предложенный вариант короткой ссылки уже существует.')
                return render_template('index.html', form=form)
        else:
            # Генерируем автоматически
            custom_id = URLMap.get_unique_short_id()

        # Сохраняем в БД
        url_map = URLMap(original=original_link, short=custom_id)
        db.session.add(url_map)
        db.session.commit()

        # Возвращаем шаблон с готовой ссылкой
        return render_template(
            'index.html',
            form=form,
            short_link=url_for(
                'redirect_view', short=custom_id, _external=True)
        )

    return render_template('index.html', form=form)


@app.route('/files', methods=['GET', 'POST'])
async def files_view():
    """Страница загрузки файлов на Яндекс.Диск (асинхронная)."""
    form = FileForm()
    results = []  # Список для хранения пар (имя файла, короткая ссылка)

    if form.validate_on_submit():
        # Получаем список файлов из формы
        files = form.files.data

        # Асинхронно загружаем файлы на Яндекс.Диск
        # Функция вернет список прямых ссылок от API Яндекса
        try:
            yadisk_links = await upload_files_to_disk(files)
        except Exception as e:
            flash(f'Ошибка при загрузке файлов: {e}')
            return render_template('files.html', form=form)

        # Генерируем короткие ссылки и сохраняем в БД
        for file, yadisk_link in zip(files, yadisk_links):
            short_id = URLMap.get_unique_short_id()

            # Сохраняем в БД (оригинальная ссылка = ссылка на Яндекс.Диск)
            url_map = URLMap(original=yadisk_link, short=short_id)
            db.session.add(url_map)

            # Формируем полную короткую ссылку для отображения
            short_link = url_for(
                'redirect_view', short=short_id, _external=True)
            results.append({
                'filename': file.filename,
                'short_link': short_link
            })

        db.session.commit()
        # Возвращаем страницу с результатами (статус 200)
        return render_template('files.html', form=form, results=results)

    return render_template('files.html', form=form)


@app.route('/<string:short>')
def redirect_view(short):
    """Перенаправление по короткой ссылке."""
    url_map = URLMap.query.filter_by(short=short).first()
    if url_map:
        return redirect(url_map.original)

    # Если ссылка не найдена, отдаем кастомную 404
    return render_template('404.html'), 404