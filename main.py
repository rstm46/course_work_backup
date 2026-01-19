import requests
from tqdm import tqdm
import json
import os


class YandexDiscAPI:
    base_url = 'https://cloud-api.yandex.net'

    def __init__(self, token):
        self.headers = {'Authorization': f'OAuth {token}'}

    def create_folder(self, folder):
        params = {'path': folder}
        response = requests.put(f'{self.base_url}/v1/disk/resources',
                                headers=self.headers,
                                params=params)

        if response.status_code not in (201, 409):
            print(f"❌ Ошибка создания папки '{folder}': {response.status_code}")
            return False
        else:
            print(f"✅ Папка '{folder}' создана")
            return True

    def cat_upload_file(self, folder, text):
        '''Загрузить картинку в папку с прогресс-баром и сохранить JSON'''

        file_name = f'{text.replace(" ", "_")}.jpg'
        disk_path = f'{folder}/{file_name}'

        cat_url = f'https://cataas.com/cat/says/{text}'

        params = {
            'url': cat_url,
            'path': disk_path
        }

        print(f"\nЗагрузка картинки с текстом: '{text}'")

        with tqdm(total=100, desc="Прогресс", bar_format='{l_bar}{bar}| {n_fmt}%') as pbar:
            response = requests.post(f'{self.base_url}/v1/disk/resources/upload',
                                     headers=self.headers,
                                     params=params)
            pbar.update(50)

            if response.status_code == 202:
                print(f"✅ Картинка принята в обработку")

                pbar.update(30)

                info_response = requests.get(f'{self.base_url}/v1/disk/resources',
                                             headers=self.headers,
                                             params={'path': disk_path, 'fields': 'size'})

                pbar.update(10)

                if info_response.status_code == 200:
                    file_size = info_response.json().get('size', 0)
                else:
                    file_size = 0

                # Загружаем старый JSON или создаем новый
                if os.path.exists('upload_info.json'):
                    with open('upload_info.json', 'r', encoding='utf-8') as f:
                        json_data = json.load(f)
                else:
                    json_data = {'files': []}

                # Добавляем новый файл
                json_data.setdefault('files', []).append({
                    'file': file_name,
                    'size': file_size,
                    'folder': folder,
                    'text': text
                })

                with open('upload_info.json', 'w', encoding='utf-8') as f:
                    json.dump(json_data, f, indent=2, ensure_ascii=False)

                pbar.update(10)

                print(f"✅ JSON обновлен (всего файлов: {len(json_data['files'])})")
                print(f"📊 Размер файла: {file_size} байт")
                return True
            else:
                print(f'❌ Ошибка загрузки: {response.status_code}')
                return False



token = input('Введите токен Яндекс.Диска: ').strip()
text = input('Введите текст для картинки: ').strip()
user1 = YandexDiscAPI(token)
user1.create_folder('PY-142')
user1.cat_upload_file('PY-142', text)








