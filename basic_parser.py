import requests
from bs4 import BeautifulSoup

KEYWORDS = ['дизайн', 'фото', 'web', 'python']


def parse_habr_articles():
    url = 'https://habr.com/ru/articles/'

    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }

    response = requests.get(url, headers=headers)

    if response.status_code != 200:
        print(f"Ошибка: {response.status_code}")
        return

    soup = BeautifulSoup(response.text, 'html.parser')
    articles = soup.find_all('article')

    print(f"Найдено статей: {len(articles)}\n")
    print("=" * 80)

    for article in articles:
        # Ищем заголовок - пробуем разные селекторы
        title = None
        link = None

        # Вариант 1: Ищем ссылку с классом tm-title__link
        title_tag = article.find('a', class_='tm-title__link')
        if title_tag:
            title = title_tag.get_text(strip=True)
            link = title_tag['href']

        # Вариант 2: Ищем h2 с ссылкой внутри
        if not title:
            h2_tag = article.find('h2')
            if h2_tag:
                a_tag = h2_tag.find('a')
                if a_tag:
                    title = a_tag.get_text(strip=True)
                    link = a_tag['href']

        # Вариант 3: Ищем любую ссылку, начинающуюся с /ru/articles/
        if not title:
            all_links = article.find_all('a', href=True)
            for a in all_links:
                href = a['href']
                if '/articles/' in href and '/users/' not in href:
                    title = a.get_text(strip=True)
                    link = href
                    break

        if not title:
            continue

        # Делаем ссылку абсолютной
        if not link.startswith('http'):
            link = f'https://habr.com{link}'

        # Дата
        date_tag = article.find('time')
        date = date_tag.get('datetime', '')[:10] if date_tag else 'Нет даты'

        # Собираем весь текст
        all_text = article.get_text().lower()

        # Проверяем ключевые слова
        found_keywords = [kw for kw in KEYWORDS if kw.lower() in all_text]

        if found_keywords:
            print(f"Дата: {date}")
            print(f"Заголовок: {title}")
            print(f"Ссылка: {link}")
            print(f"Ключевые слова: {', '.join(found_keywords)}")
            print("-" * 80)


if __name__ == '__main__':
    print(f"Парсинг Хабра... Ключевые слова: {', '.join(KEYWORDS)}\n")
    parse_habr_articles()