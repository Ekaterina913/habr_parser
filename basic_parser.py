import requests
from bs4 import BeautifulSoup

# 1. Определяем список ключевых слов
KEYWORDS = ['дизайн', 'фото', 'web', 'python']

# 2. Делаем запрос к странице со списком статей
URL = 'https://habr.com/ru/articles/'

# Добавляем User-Agent, чтобы Хабр не блокировал запрос
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
}

response = requests.get(URL, headers=headers)

# Проверяем, что запрос прошёл успешно
if response.status_code != 200:
    print(f"Ошибка запроса: {response.status_code}")
else:
    # 3. Парсим HTML-код страницы
    soup = BeautifulSoup(response.text, 'html.parser')

    # 4. Находим все блоки со статьями
    articles = soup.find_all('article', class_='tm-articles-list__item')

    print(f"Найдено статей на странице: {len(articles)}")
    print("=" * 60)

    if len(articles) == 0:
        print("Статьи не найдены! Возможно, изменилась разметка Хабра.")
        print("Сохраняю HTML в файл для проверки...")
        with open('habr_page.html', 'w', encoding='utf-8') as f:
            f.write(response.text)
        print("Файл habr_page.html сохранён. Открой его в браузере.")
    else:
        # 5. Проходим по каждой статье
        found_count = 0
        for i, article in enumerate(articles):
            print(f"\n--- Статья #{i + 1} ---")

            # Извлекаем текст превью
            try:
                preview_text = article.find('div', class_='tm-article-snippet__lead').text.lower()
            except AttributeError:
                preview_text = ''

            # Также добавляем заголовок к поиску
            try:
                title_elem = article.find('a', class_='tm-title__link')
                title_text = title_elem.text.lower() if title_elem else ''
            except AttributeError:
                title_text = ''

            # Объединяем всё, что доступно в превью
            full_preview = preview_text + ' ' + title_text

            print(f"Превью (первые 100 символов): {full_preview[:100]}...")

            # 6. Проверяем, есть ли хотя бы одно ключевое слово в превью
            matched_keywords = [kw for kw in KEYWORDS if kw.lower() in full_preview]

            if matched_keywords:
                print(f"✅ Найдено совпадение: {matched_keywords}")
                found_count += 1

                # Извлекаем заголовок
                title = title_elem.text.strip() if title_elem else 'Заголовок не найден'

                # Извлекаем ссылку
                link = title_elem['href'] if title_elem else ''
                # Ссылка может быть относительной — добавляем домен
                if link and not link.startswith('http'):
                    link = 'https://habr.com' + link

                # Извлекаем дату публикации
                date_element = article.find('time')
                date = date_element.text.strip() if date_element else 'Дата не найдена'

                # 7. Выводим результат в нужном формате
                print(f"РЕЗУЛЬТАТ: {date} – {title} – {link}")
            else:
                print("❌ Нет совпадений с ключевыми словами")

        print("\n" + "=" * 60)
        print(f"Итого найдено подходящих статей: {found_count}")