from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import csv

def parse_course_card(card):
    """Извлекает данные из карточки курса"""
    try:
        title = card.find_element(By.CSS_SELECTOR, ".course-card__title").text
    except:
        title = "NULL"
    
    try:
        author = card.find_element(By.CSS_SELECTOR, ".course-card__author").text
    except:
        author = "NULL"
    
    try:
        rating = card.find_element(By.CSS_SELECTOR, "[data-type='rating'] span:last-child").text
    except:
        rating = "NULL"
    
    try:
        students = card.find_element(By.CSS_SELECTOR, "[data-type='learners'] span:last-child").text
    except:
        students = "NULL"
    
    try:
        workload = card.find_element(By.CSS_SELECTOR, "[data-type='workload'] span:last-child").text
    except:
        workload = "NULL"
    
    try:
        card.find_element(By.CSS_SELECTOR, "[data-type='certificate']")
        certificate = "Да"
    except:
        certificate = "NULL"
    
    try:
        price_elem = card.find_element(By.CSS_SELECTOR, ".course-card__price")
        if "бесплатно" in price_elem.text.lower():
            price = "Бесплатно"
        else:
            price = card.find_element(By.CSS_SELECTOR, ".display-price__price_discount, .display-price__price").text
    except:
        price = "NULL"
    
    return {
        "Название": title,
        "Автор": author,
        "Оценка": rating,
        "Студенты": students,
        "Время": workload,
        "Сертификат": certificate,
        "Цена": price
    }

def parse_section(driver, section):
    """Парсит секцию с курсами"""
    driver.execute_script("arguments[0].removeAttribute('data-hidden')", section)
    driver.execute_script("arguments[0].scrollIntoView(true);", section)
    time.sleep(2)
    
    # Ждем загрузки первых 6 карточек
    wait = WebDriverWait(driver, 10)
    wait.until(lambda d: len(section.find_elements(By.CSS_SELECTOR, ".course-card:not([data-loading])")) >= 6)
    
    # Кликаем на правую стрелку для загрузки следующих 5 курсов
    try:
        right_arrow = section.find_element(By.CSS_SELECTOR, ".horizontal-scroller__scroll-btn_right")
        driver.execute_script("arguments[0].click();", right_arrow)
        time.sleep(2)
        wait.until(lambda d: len(section.find_elements(By.CSS_SELECTOR, ".course-card:not([data-loading])")) >= 11)
    except:
        pass
    
    cards = section.find_elements(By.CSS_SELECTOR, ".course-cards__item")[:11]
    courses = []
    
    for card in cards:
        class_attr = card.get_attribute("class")
        if "course-cards__dummy-card" not in class_attr:
            course_data = parse_course_card(card)
            courses.append(course_data)
    
    return courses

def main():
    driver = webdriver.Chrome()
    driver.get("https://stepik.org/catalog")
    
    wait = WebDriverWait(driver, 15)
    wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, '.catalog-block-full-course-lists')))
    
    time.sleep(3)
    
    # Устанавливаем масштаб 30% и удаляем лишние блоки
    driver.execute_script("""
        document.body.style.zoom = '30%';
        
        // Оставляем только блок с курсами
        let targetBlock = document.querySelector('[data-kind="full_course_lists"]');
        if (targetBlock) {
            document.body.innerHTML = '';
            document.body.appendChild(targetBlock);
            
            // Убираем data-hidden у всех секций
            let sections = document.querySelectorAll('.catalog-block-full-course-lists__tabpanel');
            sections.forEach(section => section.removeAttribute('data-hidden'));
        }
    """)
    
    time.sleep(2)
    
    sections = driver.find_elements(By.CSS_SELECTOR, ".catalog-block-full-course-lists__tabpanel")
    
    all_courses = []
    for section in sections:
        courses = parse_section(driver, section)
        all_courses.append(courses)
    
    # Вывод в консоль
    for i, courses in enumerate(all_courses, 1):
        print(f"\n{'='*60}")
        print(f"СПИСОК {i} ({len(courses)} курсов)")
        print('='*60)
        for j, course in enumerate(courses, 1):
            print(f"\nКурс {j}:")
            for key, value in course.items():
                print(f"  {key}: {value}")
    
    # Сохранение в CSV файл
    with open('stepik_courses.csv', 'w', encoding='utf-8-sig', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['Список', 'Номер', 'Название', 'Автор', 'Оценка', 'Студенты', 'Время', 'Сертификат', 'Цена'])
        
        for i, courses in enumerate(all_courses, 1):
            for j, course in enumerate(courses, 1):
                writer.writerow([
                    f"Список {i}",
                    j,
                    course['Название'],
                    course['Автор'],
                    course['Оценка'],
                    course['Студенты'],
                    course['Время'],
                    course['Сертификат'],
                    course['Цена']
                ])
    
    print(f"\n{'='*60}")
    print("Данные сохранены в файл: stepik_courses.csv")
    print('='*60)
    
    driver.quit()

if __name__ == "__main__":
    main()
