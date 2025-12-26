"""
Пример использования EmailGenerator для генерации персонализированных email-сообщений.
"""

import json
from email_generator import EmailGenerator


def main():
    """Основная функция для демонстрации работы EmailGenerator."""
    
    # Инициализация генератора
    print("Инициализация EmailGenerator...")
    try:
        generator = EmailGenerator(model_name="llama3")
        print("✓ EmailGenerator успешно инициализирован\n")
    except Exception as e:
        print(f"✗ Ошибка инициализации: {e}")
        print("Убедитесь, что Ollama запущен и модель llama3 установлена.")
        print("Для установки модели выполните: ollama pull llama3")
        return
    
    # Пример 1: Рекламное сообщение
    print("=" * 60)
    print("Пример 1: Генерация рекламного email-сообщения")
    print("=" * 60)
    
    advertising_data = json.dumps({
        "user_name": "Анна",
        "user_email": "anna@example.com",
        "product_info": "Новая коллекция весенней одежды со скидкой 30%",
        "content": "реклама акция скидка товар"
    }, ensure_ascii=False)
    
    try:
        ad_email = generator.run(advertising_data)
        print(ad_email)
        print("\n")
    except Exception as e:
        print(f"Ошибка: {e}\n")
    
    # Пример 2: Новостная рассылка
    print("=" * 60)
    print("Пример 2: Генерация новостной рассылки")
    print("=" * 60)
    
    newsletter_data = json.dumps({
        "user_name": "Дмитрий",
        "user_email": "dmitry@example.com",
        "news_content": "Запуск новой версии приложения с улучшенным интерфейсом и новыми функциями",
        "content": "новости рассылка обновления события"
    }, ensure_ascii=False)
    
    try:
        newsletter_email = generator.run(newsletter_data)
        print(newsletter_email)
        print("\n")
    except Exception as e:
        print(f"Ошибка: {e}\n")
    
    # Пример 3: Корпоративное сообщение
    print("=" * 60)
    print("Пример 3: Генерация корпоративного email-сообщения")
    print("=" * 60)
    
    corporate_data = json.dumps({
        "user_name": "Елена Петровна",
        "user_email": "elena@company.com",
        "corporate_info": "Плановое совещание отдела разработки завтра в 14:00 в конференц-зале",
        "content": "корпоратив деловой официально бизнес"
    }, ensure_ascii=False)
    
    try:
        corporate_email = generator.run(corporate_data)
        print(corporate_email)
        print("\n")
    except Exception as e:
        print(f"Ошибка: {e}\n")
    
    # Пример 4: Простая строка (автоматическое определение типа)
    print("=" * 60)
    print("Пример 4: Генерация из простой строки")
    print("=" * 60)
    
    simple_data = "Пользователь: Иван. Новый продукт - умные часы с функцией мониторинга здоровья. Скидка 20% до конца месяца."
    
    try:
        simple_email = generator.run(simple_data)
        print(simple_email)
        print("\n")
    except Exception as e:
        print(f"Ошибка: {e}\n")


if __name__ == "__main__":
    main()


