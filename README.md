# Quotes App (Django)

Страница со случайной (взвешенной) цитатой, добавление цитат, лайк/дизлайк, просмотры, топ‑10.

## Запуск локально

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Админка: `/admin/` (создайте суперпользователя при необходимости).

## Взвешенная выдача
Вероятность показа каждой цитаты пропорциональна полю `weight`.

## Деплой (варианты)

### PythonAnywhere
1. Загрузите код репозиторием или ZIP.
2. Создайте Web app: Django, Python 3.x.
3. WSGI: модуль `quotes_project.wsgi`.
4. Установите зависимости: `pip install -r requirements.txt`.
5. Выполните миграции и collectstatic:
   ```bash
   python manage.py migrate
   python manage.py collectstatic --noinput
   ```
6. Перезапустите веб‑приложение.

### ngrok (локально)
```bash
python manage.py runserver 0.0.0.0:8000
ngrok http 8000
```
Ссылку из ngrok отправьте в письмо.

## ТЗ покрыто
- Случайная цитата (взвешенно), добавление, запрет дублей, ≤3 на источник.
- Просмотры, лайк/дизлайк, топ‑10.
- Вес задаётся и редактируется через UI.

