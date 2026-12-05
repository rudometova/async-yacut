import asyncio
import urllib
import aiohttp
from flask import current_app

API_HOST = 'https://cloud-api.yandex.net/'
API_VERSION = 'v1'
REQUEST_UPLOAD_URL = f'{API_HOST}{API_VERSION}/disk/resources/upload'
DOWNLOAD_LINK_URL = f'{API_HOST}{API_VERSION}/disk/resources/download'


async def upload_file_to_disk(session, file_storage):
    """Асинхронно загружает ОДИН файл на Яндекс.Диск и возвращает ссылку на скачивание."""
    token = current_app.config.get('DISK_TOKEN')
    auth_headers = {'Authorization': f'OAuth {token}'}
    
    filename = file_storage.filename
    # Путь в папке приложения (как требует Яндекс)
    path = f'app:/{filename}'
    
    # 1. Получаем ссылку для загрузки (GET)
    async with session.get(
        REQUEST_UPLOAD_URL, 
        headers=auth_headers, 
        params={'path': path, 'overwrite': 'True'}
    ) as resp:
        data = await resp.json()
        if resp.status != 200:
            raise Exception(data.get('message', 'Ошибка загрузки'))
        upload_url = data['href']

    # 2. Загружаем сам файл (PUT)
    file_data = file_storage.read() 
    async with session.put(upload_url, data=file_data) as resp:
        if resp.status != 201:
            raise Exception('Ошибка при передаче файла на Диск')
        
        location = resp.headers.get('Location')
        location = urllib.parse.unquote(location)
        disk_path = location.replace('/disk', '')

    # 3. Получаем постоянную ссылку на скачивание (GET)
    async with session.get(
        DOWNLOAD_LINK_URL, 
        headers=auth_headers, 
        params={'path': disk_path}
    ) as resp:
        data = await resp.json()
        return data['href']


async def upload_files_to_disk(files):
    """Асинхронно загружает СПИСОК файлов и возвращает список ссылок."""
    async with aiohttp.ClientSession() as session:
        tasks = [
            asyncio.ensure_future(upload_file_to_disk(session, file))
            for file in files
        ]
        return await asyncio.gather(*tasks)