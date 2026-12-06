import asyncio
import urllib
import aiohttp
from http import HTTPStatus
from flask import current_app
from yacut.constants import REQUEST_UPLOAD_URL, DOWNLOAD_LINK_URL


async def upload_file_to_disk(session, file_storage):
    """Загружает файл на Яндекс.Диск и возвращает ссылку."""
    token = current_app.config.get('DISK_TOKEN')
    auth_headers = {'Authorization': f'OAuth {token}'}
    filename = file_storage.filename
    path = 'app:' + f'/{filename}'
    async with session.get(
        REQUEST_UPLOAD_URL,
        headers=auth_headers,
        params={'path': path, 'overwrite': 'True'}
    ) as resp:
        data = await resp.json()
        if resp.status != HTTPStatus.OK:
            raise Exception(data.get('message', 'Ошибка загрузки'))
        upload_url = data['href']

    file_data = file_storage.read()
    async with session.put(upload_url, data=file_data) as resp:
        if resp.status != HTTPStatus.CREATED:
            raise Exception('Ошибка при передаче файла на Диск')
        location = resp.headers.get('Location')
        location = urllib.parse.unquote(location)
        disk_path = location.replace('/disk', '')

    async with session.get(
        DOWNLOAD_LINK_URL,
        headers=auth_headers,
        params={'path': disk_path}
    ) as resp:
        data = await resp.json()
        return data['href']


async def upload_files_to_disk(files):
    """Загружает список файлов и возвращает список ссылок."""
    async with aiohttp.ClientSession() as session:
        tasks = [
            asyncio.ensure_future(upload_file_to_disk(session, file))
            for file in files
        ]
        return await asyncio.gather(*tasks)