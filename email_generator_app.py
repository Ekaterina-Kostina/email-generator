"""
Интерактивное приложение для генерации email-сообщений.
Позволяет пользователю выбрать тип email и ввести данные для генерации.
"""

import json
import sys
from email_generator import EmailGenerator, EmailType


def print_header():
    """Вывод заголовка приложения."""
    print("=" * 60)
    print("ГЕНЕРАТОР EMAIL-СООБЩЕНИЙ")
    print("=" * 60)
    print()


def print_menu():
    """Вывод меню выбора типа email."""
    print("\nВыберите тип email-сообщения:")
    print("1. Рекламное сообщение")
    print("2. Новостная рассылка")
    print("3. Корпоративное сообщение")
    print("4. Автоматическое определение (по содержимому)")
    print("0. Выход")
    print()


def get_email_type_choice():
    """
    Получение выбора типа email от пользователя.
    
    Returns:
        EmailType или None: Выбранный тип email или None для выхода
    """
    while True:
        try:
            choice = input("Введите номер (0-4): ").strip()
            
            if choice == "0":
                return None
            elif choice == "1":
                return EmailType.ADVERTISING
            elif choice == "2":
                return EmailType.NEWSLETTER
            elif choice == "3":
                return EmailType.CORPORATE
            elif choice == "4":
                return "auto"  # Автоматическое определение
            else:
                print("❌ Неверный выбор. Пожалуйста, введите число от 0 до 4.")
        except KeyboardInterrupt:
            print("\n\nВыход из программы...")
            sys.exit(0)
        except Exception as e:
            print(f"❌ Ошибка: {e}")


def get_user_data(email_type):
    """
    Получение данных от пользователя в зависимости от типа email.
    
    Args:
        email_type: Тип email или "auto" для автоматического определения
        
    Returns:
        str: JSON строка с данными пользователя
    """
    data = {}
    
    print("\n" + "=" * 60)
    print("Введите данные для генерации email:")
    print("=" * 60)
    
    # Общие данные
    user_name = input("\nИмя получателя (необязательно): ").strip()
    if user_name:
        data["user_name"] = user_name
    
    user_email = input("Email получателя (необязательно): ").strip()
    if user_email:
        data["user_email"] = user_email
    
    # Специфичные данные в зависимости от типа
    product_info = ""
    news_content = ""
    corporate_info = ""
    
    if email_type == EmailType.ADVERTISING or email_type == "auto":
        product_info = input("\nИнформация о продукте/услуге: ").strip()
        if product_info:
            data["product_info"] = product_info
            data["product"] = product_info
            data["service"] = product_info
    
    if email_type == EmailType.NEWSLETTER or email_type == "auto":
        news_content = input("\nСодержание новостей: ").strip()
        if news_content:
            data["news_content"] = news_content
            data["news"] = news_content
            data["updates"] = news_content
    
    if email_type == EmailType.CORPORATE or email_type == "auto":
        corporate_info = input("\nКорпоративная информация: ").strip()
        if corporate_info:
            data["corporate_info"] = corporate_info
            data["business_info"] = corporate_info
            data["meeting_info"] = corporate_info
    
    # Дополнительная информация для автоматического определения
    if email_type == "auto":
        additional_info = input("\nДополнительная информация (описание контекста): ").strip()
        if additional_info:
            data["content"] = additional_info
            data["description"] = additional_info
    
    # Если ничего не введено, запрашиваем общую информацию
    has_data = bool(user_name or product_info or news_content or corporate_info)
    if not has_data:
        general_info = input("\nВведите общую информацию для email: ").strip()
        if general_info:
            data["content"] = general_info
    
    return json.dumps(data, ensure_ascii=False)


def generate_email(generator, user_data, email_type=None):
    """
    Генерация email-сообщения.
    
    Args:
        generator: Экземпляр EmailGenerator
        user_data: Данные пользователя в формате JSON строки
        email_type: Тип email (опционально, для принудительного выбора)
        
    Returns:
        str: Сгенерированное email-сообщение
    """
    try:
        # Если тип указан явно, добавляем его в данные
        if email_type and email_type != "auto":
            data = json.loads(user_data)
            if email_type == EmailType.ADVERTISING:
                data["content"] = "реклама акция скидка товар услуга"
            elif email_type == EmailType.NEWSLETTER:
                data["content"] = "новости рассылка обновления события"
            elif email_type == EmailType.CORPORATE:
                data["content"] = "корпоратив деловой официально бизнес"
            user_data = json.dumps(data, ensure_ascii=False)
        
        print("\n" + "=" * 60)
        print("Генерация email-сообщения...")
        print("=" * 60)
        print("⏳ Пожалуйста, подождите...\n")
        
        result = generator.run(user_data)
        
        return result
        
    except Exception as e:
        raise RuntimeError(f"Ошибка при генерации: {str(e)}")


def save_email_to_file(email_text, filename=None):
    """
    Сохранение email в файл.
    
    Args:
        email_text: Текст email-сообщения
        filename: Имя файла (опционально)
    """
    if filename is None:
        from datetime import datetime
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"email_{timestamp}.txt"
    
    try:
        with open(filename, "w", encoding="utf-8") as f:
            f.write(email_text)
        print(f"✅ Email сохранен в файл: {filename}")
    except Exception as e:
        print(f"❌ Ошибка при сохранении файла: {e}")


def main():
    """Основная функция приложения."""
    print_header()
    
    # Инициализация генератора
    print("Инициализация генератора email...")
    try:
        generator = EmailGenerator(model_name="llama3")
        print("✅ Генератор успешно инициализирован!")
    except Exception as e:
        print(f"❌ Ошибка инициализации: {e}")
        print("\nУбедитесь, что:")
        print("1. Ollama запущен")
        print("2. Модель llama3 установлена (ollama pull llama3)")
        input("\nНажмите Enter для выхода...")
        sys.exit(1)
    
    # Основной цикл приложения
    while True:
        try:
            print_menu()
            email_type = get_email_type_choice()
            
            if email_type is None:
                print("\n👋 До свидания!")
                break
            
            # Получение данных от пользователя
            user_data = get_user_data(email_type)
            
            if not user_data or user_data == "{}":
                print("❌ Данные не введены. Попробуйте снова.")
                continue
            
            # Генерация email
            try:
                result = generate_email(generator, user_data, email_type)
                
                # Вывод результата
                print("\n" + "=" * 60)
                print("СГЕНЕРИРОВАННОЕ EMAIL-СООБЩЕНИЕ:")
                print("=" * 60)
                print(result)
                print("=" * 60)
                
                # Предложение сохранить
                save_choice = input("\n💾 Сохранить в файл? (y/n): ").strip().lower()
                if save_choice in ["y", "yes", "да", "д"]:
                    filename = input("Имя файла (Enter для автоматического): ").strip()
                    if not filename:
                        filename = None
                    save_email_to_file(result, filename)
                
            except Exception as e:
                print(f"\n❌ Ошибка: {e}")
            
            # Предложение продолжить
            print("\n" + "-" * 60)
            continue_choice = input("Создать еще одно сообщение? (y/n): ").strip().lower()
            if continue_choice not in ["y", "yes", "да", "д"]:
                print("\n👋 До свидания!")
                break
                
        except KeyboardInterrupt:
            print("\n\n👋 Выход из программы...")
            sys.exit(0)
        except Exception as e:
            print(f"\n❌ Неожиданная ошибка: {e}")
            continue_choice = input("\nПродолжить? (y/n): ").strip().lower()
            if continue_choice not in ["y", "yes", "да", "д"]:
                break


if __name__ == "__main__":
    main()

