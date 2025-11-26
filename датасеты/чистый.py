from selenium.webdriver import Chrome
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait 
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException
from selenium_stealth import stealth
from bs4 import BeautifulSoup
from time import sleep
import random
import time
import re
import json
import os
from datetime import datetime
from selenium.webdriver.common.action_chains import ActionChains

# Списки для хранения данных
all_titles = []
all_text = []
all_urls = []
all_dates = []
all_ratings = []
all_comments = []

# Переменные для управления чанками
CHUNK_SIZE = 500
current_chunk = 1
articles_parsed = 0
DATA_FOLDER = r"C:\Users\тай дай хакер\Desktop\датасеты\parc"

all_agents = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/117.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/116.0.0.0 Safari/537.36 Edg/120.0.0.0"
]


def save_current_chunk():
    global current_chunk, articles_parsed
    
    start_index = (current_chunk - 1) * CHUNK_SIZE
    end_index = min(articles_parsed - 1, len(all_titles) - 1)
    
    # Создаем папку для данных если её нет
    if not os.path.exists(DATA_FOLDER):
        os.makedirs(DATA_FOLDER)
        print(f"Создана папка: {DATA_FOLDER}")
    

    data = {
        'metadata': {
            'chunk_number': current_chunk,
            'start_index': start_index,
            'end_index': end_index,
            'saved_at': datetime.now().isoformat(),
            'total_articles_in_chunk': end_index - start_index + 1,
            'total_articles_parsed': articles_parsed
        },
        'articles': []
    }
    
    # Добавляем статьи текущего чанка
    for i in range(start_index, end_index + 1):
        if i < len(all_titles):  # Защита от выхода за границы
            article_data = {
                'id': i + 1,
                'title': all_titles[i],
                'url': all_urls[i],
                'date': all_dates[i],
                'comments': all_comments[i],
                'rating': all_ratings[i],
                'text': all_text[i]
            }
            data['articles'].append(article_data)
    
    # Сохраняем в файл
    filename = f"articles_chunk_{current_chunk:03d}_{start_index+1:04d}_{end_index+1:04d}.json"
    filepath = os.path.join(DATA_FOLDER, filename)
    
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    print(f"Сохранен чанк {current_chunk}: статьи {start_index+1}-{end_index+1} в {filepath}")
    current_chunk += 1


def process_paragraphs(html_content):
    soup = BeautifulSoup(html_content, 'html.parser')

    content_div = soup.find('div', class_='text-content')
    if not content_div:
        return "Контент не найден"
        
    paragraphs = content_div.find_all('p')
    result_text = []

    for paragraph in paragraphs:
        paragraph_text = ""

        for element in paragraph.contents:
            if isinstance(element, str):
                paragraph_text += element
            elif element.name == 'span' and element.get('data-type'):
                data_props = element.get('data-props', '{}')
                try:
                    props = json.loads(data_props.replace('{{', '{').replace('}}', '}'))
                    slug = props.get('slug', '')
                    paragraph_text += slug
                except json.JSONDecodeError:
                    pass
            elif element.name == 'a':
                link_text = element.get_text()
                paragraph_text += link_text

        paragraph_text = re.sub(r' == \$0', '', paragraph_text)
        paragraph_text = paragraph_text.replace('Аnbsp;', ' ')
        paragraph_text = paragraph_text.replace('\xa0', ' ')
        paragraph_text = paragraph_text.strip()
        
        if paragraph_text:
            result_text.append(paragraph_text)
    
    return ' '.join(result_text)


chrome_options = Options()
selected_agent = random.choice(all_agents)
chrome_options.add_argument(f"--user-agent={selected_agent}")
chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
chrome_options.add_experimental_option('useAutomationExtension', False)

service = Service(r'C:\chromedriver-win64\chromedriver.exe')
browser = Chrome(service=service, options=chrome_options)

stealth(browser, user_agent=selected_agent, languages=['ru-RU','ru','en-US','en'],vendor='Google Inc.',platform='Win32')

url = 'https://www.cybersport.ru/'
browser.get(url)
time.sleep(10)

wait = WebDriverWait(browser, 10)
show_more_button = wait.until(EC.presence_of_element_located((By.XPATH, '//button[contains(text(), "Показать еще")]')))
browser.execute_script("arguments[0].scrollIntoView(true);", show_more_button)
time.sleep(1)
actions = ActionChains(browser)
actions.move_to_element(show_more_button).click().perform()
time.sleep(5)


articles = browser.find_elements(By.CSS_SELECTOR, "div.rounded-block.root_d51Rr")
while len(articles) <= 5501:
    browser.execute_script("window.scrollTo(0, document.body.scrollHeight);")
    time.sleep(1)
    articles = browser.find_elements(By.CSS_SELECTOR, "div.rounded-block.root_d51Rr")
    print(len(articles))


articles = browser.find_elements(By.CSS_SELECTOR, "div.rounded-block.root_d51Rr")
print(f"Всего загружено статей: {len(articles)}")

main_window = browser.current_window_handle


num_articles = 5501

for i in range(num_articles):
    articles = browser.find_elements(By.CSS_SELECTOR, "div.rounded-block.root_d51Rr")
    article = articles[i]
    
    print(f'Обрабатываем статью {i+1}/{num_articles}')
    time.sleep(1)

    try:
        title_elem = article.find_element(By.CSS_SELECTOR, 'h3.title_nSS03').text
        all_titles.append(title_elem)
    except NoSuchElementException:
        print(f"  Заголовок не найден для статьи {i+1}")
        all_titles.append("Нет заголовка")
        
        all_urls.append("Нет ссылки")
        all_dates.append("Нет даты")
        all_comments.append("0")
        all_ratings.append("нет рейтинга")
        all_text.append("Нет текста")
        articles_parsed += 1
        continue

    try:
        link_elem = article.find_element(By.CSS_SELECTOR, 'a.link_CocWY').get_attribute('href')
        all_urls.append(link_elem)
    except NoSuchElementException:
        print(f"  Ссылка не найдена для статьи {i+1}")
        all_urls.append("Нет ссылки")
        # Добавляем заглушки для остальных полей
        all_dates.append("Нет даты")
        all_comments.append("0")
        all_ratings.append("нет рейтинга")
        all_text.append("Нет текста")
        articles_parsed += 1
        continue

    try:
        time_element = article.find_element(By.TAG_NAME, "time").get_attribute('datetime')
        all_dates.append(time_element)
    except NoSuchElementException:
        print(f"  Дата не найдена ")
        all_dates.append("Нет даты")

    try:
        commen_elem = article.find_element(By.CSS_SELECTOR, 'div.count_7Zuhe').text
        all_comments.append(commen_elem)
    except NoSuchElementException:
        print(f"  Комментарии не найдены для статьи {i+1}")
        all_comments.append("0")

    
    browser.execute_script("window.open();")
    browser.switch_to.window(browser.window_handles[-1])
    
    try:
        browser.get(all_urls[i])
        time.sleep(2)
    except Exception as e:
        print(f"  Ошибка при загрузке страницы статьи {i+1}: {e}")
        browser.close()
        browser.switch_to.window(main_window)
        
        all_ratings.append("нет рейтинга")
        all_text.append("Ошибка при загрузке страницы")
        articles_parsed += 1
        continue

    try:
        rating_elem = browser.find_element(By.CSS_SELECTOR, 'div.ratingCount_2ijz5').text
        all_ratings.append(rating_elem)
    except NoSuchElementException:
        print(f"  Рейтинг не найден для статьи {i+1}")
        all_ratings.append("нет рейтинга")

    try:
        html_content = browser.page_source
        article_description = process_paragraphs(html_content)
        all_text.append(article_description)
    except Exception as e:
        print(f"  Ошибка при обработке текста статьи {i+1}: {e}")
        all_text.append("Ошибка при обработке текста")

    browser.close()
    browser.switch_to.window(main_window)
    
    articles_parsed += 1
    
    
    if articles_parsed % CHUNK_SIZE == 0:
        save_current_chunk()
        print(f" Автосохранение:{articles_parsed}")


if articles_parsed > 0 and articles_parsed % CHUNK_SIZE != 0:
    save_current_chunk()


if all_titles:
    full_data = {
        'metadata': {
            'total_articles': len(all_titles),
            'parsed_at': datetime.now().isoformat(),
            'chunks_created': current_chunk - 1
        },
        'articles': []
    }
    
    for i in range(len(all_titles)):
        article_data = {
            'id': i + 1,
            'title': all_titles[i],
            'url': all_urls[i],
            'date': all_dates[i],
            'comments': all_comments[i],
            'rating': all_ratings[i],
            'text': all_text[i]
        }
        full_data['articles'].append(article_data)
    
    full_filename = os.path.join(DATA_FOLDER, f"articles_full_{len(all_titles)}.json")
    with open(full_filename, 'w', encoding='utf-8') as f:
        json.dump(full_data, f, ensure_ascii=False, indent=2)
    
    print(f"Полный файл сохранен: {full_filename}")

print("\nПарсинг завершен!")


browser.quit()