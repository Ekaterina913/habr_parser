import requests
from bs4 import BeautifulSoup
import time

KEYWORDS = ['дизайн', 'фото', 'web', 'python']


def parse_article_full_text(article_url):
    """Загружает полную страницу статьи и извлекает весь текст"""
    try:
        headers = {'User-Agent': 'Mozilla/5.0'}
        response = requests.get(article_url, headers=headers)
        if response.status_code != 200:
            return ""

        soup = BeautifulSoup(response.text, 'html.parser')

        # Ищем основной текст статьи
        content_tag = soup.find('div', class_='tm-article-body')
        if not content_tag:
            content_tag = soup.find('div', class_='article__content')

        if content_tag:
            return content_tag.get_text()
        return ""
    except Exception as e:
        print(f"Ошибка загрузки статьи {article_url}: {e}")
        return ""


def parse_habr_articles_with_full_text():
    """Парсит статьи и проверяет полный текст"""
    url = 'https://habr.com/ru/articles/'
    headers = {'User-Agent': 'Mozilla/5.0'}
    response = requests.get(url, headers=headers)

    if response.status_code != 200:
        print(f"Ошибка: {response.status_code}")
        return

    soup = BeautifulSoup(response.text, 'html.parser')
    articles = soup.find_all('article')

    print(f"Найдено статей: {len(articles)}\n")
    print("=" * 80)

    for article in articles:
        # Ищем заголовок и ссылку
        title = None
        link = None

        title_tag = article.find('a', class_='tm-title__link')
        if title_tag:
            title = title_tag.get_text(strip=True)
            link = title_tag['href']

        if not title:
            h2_tag = article.find('h2')
            if h2_tag:
                a_tag = h2_tag.find('a')
                if a_tag:
                    title = a_tag.get_text(strip=True)
                    link = a_tag['href']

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

        if not link.startswith('http'):
            link = f'https://habr.com{link}'

        # Дата
        date_tag = article.find('time')
        date = date_tag.get('datetime', '')[:10] if date_tag else 'Нет даты'

        # Собираем весь текст из карточки
        all_preview_text = article.get_text().lower()

        # Проверяем ключевые слова в превью
        found_in_preview = [kw for kw in KEYWORDS if kw.lower() in all_preview_text]

        if not found_in_preview:
            # Если в превью нет — загружаем полный текст
            print(f"Загружаю полный текст: {title}...")
            full_text = parse_article_full_text(link).lower()

            found_keywords = [kw for kw in KEYWORDS if kw.lower() in full_text]

            if found_keywords:
                print(f"\nДата: {date}")
                print(f"Заголовок: {title}")
                print(f"Ссылка: {link}")
                print(f"Найдено в полном тексте: {', '.join(found_keywords)}")
                print("-" * 80)

            time.sleep(0.5)
        else:
            # Если нашли в превью — выводим сразу
            print(f"\nДата: {date}")
            print(f"Заголовок: {title}")
            print(f"Ссылка: {link}")
            print(f"Найдено в превью: {', '.join(found_in_preview)}")  # ← ИСПРАВЛЕНО!
            print("-" * 80)


if __name__ == '__main__':
    print("Парсинг статей с Хабра (с полным текстом)...")
    print(f"Ключевые слова: {', '.join(KEYWORDS)}\n")
    parse_habr_articles_with_full_text()