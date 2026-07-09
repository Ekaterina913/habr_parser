import requests
from bs4 import BeautifulSoup
import time

KEYWORDS = ['дизайн', 'фото', 'web', 'python']
URL = 'https://habr.com/ru/articles/'

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
}

response = requests.get(URL, headers=headers)

if response.status_code != 200:
    print(f"Ошибка: {response.status_code}")
else:
    soup = BeautifulSoup(response.text, 'html.parser')
    articles = soup.find_all('article', class_='tm-articles-list__item')

    print(f"Найдено статей: {len(articles)}")
    print("Начинаю проверку...\n")

    found_count = 0

    for i, article in enumerate(articles, 1):
        print(f"Статья {i}/{len(articles)}...", end=" ")

        # Получаем ссылку на статью
        try:
            title_elem = article.find('a', class_='tm-title__link')
            if not title_elem:
                print(" (нет ссылки)")
                continue

            link = title_elem['href']
            if not link.startswith('http'):
                link = 'https://habr.com' + link

        except Exception as e:
            print(f"❌ (ошибка ссылки: {e})")
            continue

        # Проверяем превью
        try:
            preview_text = article.find('div', class_='tm-article-snippet__lead').text.lower()
        except AttributeError:
            preview_text = ''

        if any(keyword.lower() in preview_text for keyword in KEYWORDS):
            title = title_elem.text.strip()
            date_element = article.find('time')
            date = date_element.text.strip() if date_element else 'Дата не найдена'

            print(f"✅ (найдено в превью)")
            print(f"   {date} – {title} – {link}\n")
            found_count += 1
        else:
            # Идём в статью
            try:
                article_response = requests.get(link, headers=headers)

                if article_response.status_code == 200:
                    article_soup = BeautifulSoup(article_response.text, 'html.parser')

                    # Ищем текст статьи НЕСКОЛЬКИМИ способами
                    article_body = None

                    # Способ 1: ищем по классу article__body
                    article_body = article_soup.find('div', class_='article__body')

                    # Способ 2: ищем по data-атрибуту
                    if not article_body:
                        article_body = article_soup.find('div', {'data-article-body': True})

                    # Способ 3: ищем main article
                    if not article_body:
                        article_body = article_soup.find('main')

                    # Способ 4: ищем article с текстом
                    if not article_body:
                        article_body = article_soup.find('article')

                    if article_body:
                        full_text = article_body.text.lower()

                        if any(keyword.lower() in full_text for keyword in KEYWORDS):
                            title = title_elem.text.strip()
                            date_element = article.find('time')
                            date = date_element.text.strip() if date_element else 'Дата не найдена'

                            print(f"✅ (найдено в тексте)")
                            print(f"   {date} – {title} – {link}\n")
                            found_count += 1
                        else:
                            print("❌ (не найдено)")
                    else:
                        print("❌ (не найден блок с текстом)")
                else:
                    print(f"❌ (ошибка {article_response.status_code})")

                time.sleep(1)

            except Exception as e:
                print(f"❌ (ошибка: {e})")

    print("\n" + "=" * 70)
    print(f"ВСЕГО НАЙДЕНО: {found_count}")
    print("=" * 70)