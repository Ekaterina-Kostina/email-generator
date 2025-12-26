"""
Модуль для генерации персонализированных email-сообщений
с использованием LangChain и Ollama.
"""

from typing import Dict, Optional
from enum import Enum
import json
from langchain_community.llms import Ollama
from langchain_core.prompts import PromptTemplate


class EmailType(Enum):
    """Типы email-сообщений."""
    ADVERTISING = "advertising"
    NEWSLETTER = "newsletter"
    CORPORATE = "corporate"


class EmailGenerator:
    """
    Класс для генерации персонализированных email-сообщений.
    
    Использует LangChain для работы с LLM через Ollama.
    Автоматически определяет тип email и генерирует сообщение
    на основе входных данных пользователя.
    """
    
    def __init__(self, model_name: str = "llama3", base_url: str = "http://localhost:11434"):
        """
        Инициализация EmailGenerator.
        
        Args:
            model_name: Название модели Ollama (по умолчанию "llama3")
            base_url: URL для подключения к Ollama (по умолчанию localhost:11434)
        """
        self.model_name = model_name
        self.base_url = base_url
        self.llm = None
        self._initialize_llm()
        self._initialize_templates()
    
    def _initialize_llm(self) -> None:
        """Инициализация LLM через Ollama."""
        try:
            self.llm = Ollama(
                model=self.model_name,
                base_url=self.base_url,
                temperature=0.7,
                # Дополнительные параметры для лучшей генерации на русском
                num_predict=1000,
                repeat_penalty=1.1
            )
        except Exception as e:
            raise ConnectionError(
                f"Не удалось подключиться к Ollama. "
                f"Убедитесь, что Ollama запущен на {self.base_url}. "
                f"Ошибка: {str(e)}"
            )
    
    def _initialize_templates(self) -> None:
        """Инициализация шаблонов промптов для разных типов email."""
        self.templates = {
            EmailType.ADVERTISING: PromptTemplate(
                input_variables=["user_data", "product_info"],
                template="""Ты профессиональный копирайтер, специализирующийся на рекламных email-рассылках.

ВАЖНО: Отвечай ТОЛЬКО на русском языке. Все сообщение должно быть написано на русском языке.

На основе следующих данных пользователя создай персонализированное рекламное email-сообщение:
{user_data}

Дополнительная информация о продукте/услуге:
{product_info}

Требования к сообщению:
- Привлекательный заголовок (Subject) на русском языке
- Персонализированное обращение на русском языке
- Яркое описание преимуществ на русском языке
- Призыв к действию (CTA) на русском языке
- Профессиональный тон, но дружелюбный
- Длина: 150-250 слов
- ВСЕ ТЕКСТЫ ДОЛЖНЫ БЫТЬ НА РУССКОМ ЯЗЫКЕ

Формат ответа:
Subject: [заголовок на русском]

[тело письма на русском языке]"""
            ),
            
            EmailType.NEWSLETTER: PromptTemplate(
                input_variables=["user_data", "news_content"],
                template="""Ты редактор новостной рассылки. Создай информативное email-сообщение для рассылки.

ВАЖНО: Отвечай ТОЛЬКО на русском языке. Все сообщение должно быть написано на русском языке.

Данные подписчика:
{user_data}

Содержание новостей:
{news_content}

Требования:
- Информативный заголовок (Subject) на русском языке
- Персонализированное приветствие на русском языке
- Структурированное изложение новостей на русском языке
- Интересные факты и детали
- Профессиональный, но доступный стиль
- Длина: 200-300 слов
- ВСЕ ТЕКСТЫ ДОЛЖНЫ БЫТЬ НА РУССКОМ ЯЗЫКЕ

Формат ответа:
Subject: [заголовок на русском]

[тело письма на русском языке]"""
            ),
            
            EmailType.CORPORATE: PromptTemplate(
                input_variables=["user_data", "corporate_info"],
                template="""Ты специалист по корпоративным коммуникациям. Создай официальное email-сообщение.

ВАЖНО: Отвечай ТОЛЬКО на русском языке. Все сообщение должно быть написано на русском языке.

Информация о получателе:
{user_data}

Корпоративная информация:
{corporate_info}

Требования:
- Официальный заголовок (Subject) на русском языке
- Корректное обращение на русском языке
- Четкая структура и цель сообщения
- Профессиональный деловой стиль на русском языке
- Конкретные детали и факты
- Длина: 150-200 слов
- ВСЕ ТЕКСТЫ ДОЛЖНЫ БЫТЬ НА РУССКОМ ЯЗЫКЕ

Формат ответа:
Subject: [заголовок на русском]

[тело письма на русском языке]"""
            )
        }
    
    def _detect_email_type(self, user_data: str) -> EmailType:
        """
        Автоматическое определение типа email на основе данных пользователя.
        
        Args:
            user_data: Входные данные пользователя в формате строки или JSON
            
        Returns:
            EmailType: Определенный тип email
        """
        try:
            # Пытаемся распарсить JSON, если это строка
            if isinstance(user_data, str):
                try:
                    data = json.loads(user_data)
                except json.JSONDecodeError:
                    data = {"content": user_data}
            else:
                data = user_data
            
            # Анализируем содержимое для определения типа
            content = str(data).lower()
            
            # Ключевые слова для определения типа
            advertising_keywords = ["реклама", "акция", "скидка", "продажа", 
                                  "товар", "услуга", "предложение", "advertising",
                                  "sale", "discount", "product"]
            newsletter_keywords = ["новости", "рассылка", "обновления", "события",
                                 "newsletter", "news", "updates", "events"]
            corporate_keywords = ["корпоратив", "официально", "деловой", "бизнес",
                                "corporate", "business", "official", "meeting"]
            
            # Подсчет совпадений
            ad_score = sum(1 for keyword in advertising_keywords if keyword in content)
            news_score = sum(1 for keyword in newsletter_keywords if keyword in content)
            corp_score = sum(1 for keyword in corporate_keywords if keyword in content)
            
            # Определение типа по максимальному количеству совпадений
            scores = {
                EmailType.ADVERTISING: ad_score,
                EmailType.NEWSLETTER: news_score,
                EmailType.CORPORATE: corp_score
            }
            
            max_score = max(scores.values())
            
            # Если нет явных совпадений, используем LLM для определения
            if max_score == 0:
                return self._llm_detect_type(user_data)
            
            return max(scores, key=scores.get)
            
        except Exception as e:
            # В случае ошибки используем LLM для определения
            return self._llm_detect_type(user_data)
    
    def _llm_detect_type(self, user_data: str) -> EmailType:
        """
        Определение типа email с помощью LLM.
        
        Args:
            user_data: Входные данные пользователя
            
        Returns:
            EmailType: Определенный тип email
        """
        try:
            detection_prompt = f"""Определи тип email-сообщения на основе следующих данных:
{user_data}

Типы:
- advertising: рекламное сообщение, продвижение товаров/услуг
- newsletter: новостная рассылка, информационные обновления
- corporate: корпоративное сообщение, деловая переписка

Ответь только одним словом: advertising, newsletter или corporate.

ВАЖНО: Отвечай только на русском языке."""
            
            response = self.llm.invoke(detection_prompt).strip().lower()
            
            if "advertising" in response or "реклам" in response:
                return EmailType.ADVERTISING
            elif "newsletter" in response or "новост" in response:
                return EmailType.NEWSLETTER
            elif "corporate" in response or "корпоратив" in response:
                return EmailType.CORPORATE
            else:
                # По умолчанию возвращаем newsletter
                return EmailType.NEWSLETTER
                
        except Exception:
            # В случае ошибки возвращаем тип по умолчанию
            return EmailType.NEWSLETTER
    
    def _extract_additional_info(self, user_data: str, email_type: EmailType) -> str:
        """
        Извлечение дополнительной информации из данных пользователя
        в зависимости от типа email.
        
        Args:
            user_data: Входные данные пользователя
            email_type: Тип email
            
        Returns:
            str: Дополнительная информация для промпта
        """
        try:
            if isinstance(user_data, str):
                try:
                    data = json.loads(user_data)
                except json.JSONDecodeError:
                    data = {"content": user_data}
            else:
                data = user_data
            
            if email_type == EmailType.ADVERTISING:
                return data.get("product_info", data.get("product", 
                    data.get("service", "Информация о продукте не указана")))
            elif email_type == EmailType.NEWSLETTER:
                return data.get("news_content", data.get("news", 
                    data.get("updates", "Новости не указаны")))
            elif email_type == EmailType.CORPORATE:
                return data.get("corporate_info", data.get("business_info",
                    data.get("meeting_info", "Корпоративная информация не указана")))
            
            return str(data)
            
        except Exception:
            return "Дополнительная информация не предоставлена"
    
    def run(self, user_data: str) -> str:
        """
        Основной метод для генерации email-сообщения.
        
        Args:
            user_data: Данные пользователя в формате строки или JSON.
                      Может содержать информацию о пользователе, продукте,
                      новостях или корпоративной информации.
        
        Returns:
            str: Сгенерированное email-сообщение с заголовком и телом письма.
        
        Raises:
            ValueError: Если user_data пустой или None
            RuntimeError: Если не удалось сгенерировать сообщение
        """
        if not user_data or not user_data.strip():
            raise ValueError("user_data не может быть пустым")
        
        try:
            # Определение типа email
            email_type = self._detect_email_type(user_data)
            
            # Извлечение дополнительной информации
            additional_info = self._extract_additional_info(user_data, email_type)
            
            # Получение соответствующего шаблона
            template = self.templates[email_type]
            
            # Подготовка данных для промпта
            prompt_data = {
                "user_data": user_data,
            }
            
            # Добавление специфичной информации в зависимости от типа
            if email_type == EmailType.ADVERTISING:
                prompt_data["product_info"] = additional_info
            elif email_type == EmailType.NEWSLETTER:
                prompt_data["news_content"] = additional_info
            elif email_type == EmailType.CORPORATE:
                prompt_data["corporate_info"] = additional_info
            
            # Форматирование промпта с данными
            formatted_prompt = template.format(**prompt_data)
            
            # Добавление системной инструкции о русском языке в начало промпта
            system_instruction = "Ты пишешь только на русском языке. Все твои ответы должны быть на русском языке.\n\n"
            full_prompt = system_instruction + formatted_prompt
            
            # Генерация сообщения через LLM
            result = self.llm.invoke(full_prompt)
            
            # Преобразование результата в строку (если необходимо)
            if not isinstance(result, str):
                result = str(result)
            
            # Постобработка результата
            formatted_result = self._format_email(result)
            
            return formatted_result
            
        except ValueError:
            raise
        except Exception as e:
            raise RuntimeError(
                f"Ошибка при генерации email-сообщения: {str(e)}"
            )
    
    def _format_email(self, email_text: str) -> str:
        """
        Форматирование сгенерированного email-сообщения.
        
        Args:
            email_text: Сгенерированный текст email
            
        Returns:
            str: Отформатированное email-сообщение
        """
        # Удаление лишних пробелов и переносов строк
        lines = [line.strip() for line in email_text.split('\n') if line.strip()]
        
        # Объединение строк с правильными переносами
        formatted = '\n'.join(lines)
        
        # Убеждаемся, что есть разделение между Subject и телом
        if "Subject:" in formatted and not formatted.startswith("Subject:"):
            # Если Subject не в начале, перемещаем его
            parts = formatted.split("Subject:", 1)
            if len(parts) == 2:
                formatted = f"Subject:{parts[1]}"
        
        return formatted


if __name__ == "__main__":
    # Пример использования
    generator = EmailGenerator()
    
    # Пример 1: Рекламное сообщение
    ad_data = json.dumps({
        "user_name": "Иван",
        "product_info": "Новый смартфон с улучшенной камерой и быстрой зарядкой",
        "content": "реклама акция скидка"
    })
    
    print("=== Пример 1: Рекламное сообщение ===")
    try:
        result = generator.run(ad_data)
        print(result)
        print("\n")
    except Exception as e:
        print(f"Ошибка: {e}\n")
    
    # Пример 2: Новостная рассылка
    news_data = json.dumps({
        "user_name": "Мария",
        "news_content": "Запуск новой функции в приложении, обновление интерфейса",
        "content": "новости рассылка обновления"
    })
    
    print("=== Пример 2: Новостная рассылка ===")
    try:
        result = generator.run(news_data)
        print(result)
        print("\n")
    except Exception as e:
        print(f"Ошибка: {e}\n")
    
    # Пример 3: Корпоративное сообщение
    corp_data = json.dumps({
        "user_name": "Петр Сергеевич",
        "corporate_info": "Встреча команды завтра в 15:00, обсуждение нового проекта",
        "content": "корпоратив деловой официально"
    })
    
    print("=== Пример 3: Корпоративное сообщение ===")
    try:
        result = generator.run(corp_data)
        print(result)
        print("\n")
    except Exception as e:
        print(f"Ошибка: {e}\n")

