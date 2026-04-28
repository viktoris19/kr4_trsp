# Контрольная работа №4 / Задание 9.1
## Запуск

1. Создать виртуальное окружение и установить зависимости:
   python -m venv venv
   source venv/bin/activate          # для macOS/Linux
   pip install -r requirements.txt
2. Применить миграции:
   alembic upgrade head
3. Запустить приложение:
   uvicorn app.main:app --reload

Проверка: http://localhost:8000/