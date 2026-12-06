from http import HTTPStatus
from flask import flash, redirect, render_template, url_for
from yacut import app, db
from yacut.forms import URLForm, FileForm
from yacut.models import URLMap
from yacut.yandex_disk import upload_files_to_disk


@app.route('/', methods=['GET', 'POST'])
def index():
    form = URLForm()
    if form.validate_on_submit():
        original_link = form.original_link.data
        custom_id = form.custom_id.data
        if custom_id:
            if custom_id == 'files' or URLMap.get_by_short_id(custom_id):
                flash('Предложенный вариант короткой ссылки уже существует.')
                return render_template('index.html', form=form)
        else:
            custom_id = URLMap.get_unique_short_id()
        url_map = URLMap(original=original_link, short=custom_id)
        db.session.add(url_map)
        db.session.commit()
        return render_template(
            'index.html',
            form=form,
            short_link=url_for(
                'redirect_view', short=custom_id, _external=True
            )
        )
    return render_template('index.html', form=form)


@app.route('/files', methods=['GET', 'POST'])
async def files_view():
    form = FileForm()
    results = []

    if form.validate_on_submit():
        files = form.files.data
        try:
            yadisk_links = await upload_files_to_disk(files)
        except Exception as e:
            flash(f'Ошибка при загрузке файлов: {e}')
            return render_template('files.html', form=form)

        for file, yadisk_link in zip(files, yadisk_links):
            short_id = URLMap.get_unique_short_id()
            url_map = URLMap(original=yadisk_link, short=short_id)
            db.session.add(url_map)
            short_link = url_for(
                'redirect_view', short=short_id, _external=True
            )
            results.append({
                'filename': file.filename,
                'short_link': short_link
            })
        db.session.commit()
        return render_template('files.html', form=form, results=results)

    return render_template('files.html', form=form)


@app.route('/<string:short>')
def redirect_view(short):
    url_map = URLMap.get_by_short_id(short)
    if url_map:
        return redirect(url_map.original)
    return render_template('404.html'), HTTPStatus.NOT_FOUND