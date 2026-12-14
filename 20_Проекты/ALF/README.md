---
memory_id: 35cd7318-8d19-4307-b5c9-ea568a638ef8
hash: 595913dc803338b6186996bd002e3a22
last_indexed: '2026-07-07T09:41:49.493317'
---
# Бюро находок (Lost & Found Service)

Некоммерческий общественный сервис для поиска потерянных вещей, животных и людей.

## 🎯 Цель проекта
Создать удобную систему учета и поиска "потеряшек". Проект разрабатывается как общественная инициатива ("для себя и для людей") без рекламы и платных функций.

## 📢 Настройка уведомлений (Telegram и Почта)
Чтобы владельцы объявлений получали уведомления об откликах, необходимо настроить переменные окружения в файле `docker-compose.yml`.

### 1. Настройка Telegram (Мгновенные уведомления)
1. **Создайте бота**: Напишите [@BotFather](https://t.me/BotFather) команду `/newbot`, выберите имя и получите **API Token**.
2. **Пропишите токен**: Откройте `docker-compose.yml`, найдите параметр `TELEGRAM_BOT_TOKEN` и вставьте туда свой токен.
3. **Запустите бота**: Найдите своего бота в поиске Telegram и нажмите **Start**.
4. **Узнайте свой ID**: Нажмите кнопку "Узнать свой ID" прямо на сайте при создании объявления (она направит вас в бот).

### 2. Настройка Почты (Email уведомления)
Для отправки писем рекомендуется использовать "Пароль приложения" (это безопаснее основного пароля).
1. **Получите пароль приложения**:
   - [Инструкция для Gmail](https://support.google.com/accounts/answer/185833)
   - [Инструкция для Яндекс.Почты](https://yandex.ru/support/id/authorization/app-passwords.html)
   - [Инструкция для Mail.ru](https://help.mail.ru/mail/security/packer/pass)
2. **Заполните данные в `docker-compose.yml`**:
   - `SMTP_HOST`: например, `smtp.gmail.com` или `smtp.yandex.ru`.
   - `SMTP_PORT`: обычно `587` (TLS) или `465` (SSL).
   - `SMTP_USER`: ваша почта (например, `my-service@gmail.com`).
   - `SMTP_PASSWORD`: тот самый **пароль приложения**, который вы получили в п.1.

---

## 📂 Структура проекта
- `docs/`: Техническая документация, ТЗ, описание интерфейсов.
- `backend/`: Исходный код серверной части (FastAPI).
- `frontend/`: Исходный код веб-интерфейса (Next.js).

## 🚀 Быстрый запуск (One-Click Start)
Мы придерживаемся принципа **"Запуск одной кнопкой"**.
1. **Запустите файл `run_alf.bat`** в корне проекта.
2. Скрипт сам поднимет базу данных, бэкенд, фронтенд и бота.

---
*Статус: Активная разработка. Реализована система публичных откликов и Telegram-интеграция.*

## Связанные материалы и происхождение

### Требования, проектирование, эксплуатация и датированные материалы

- [CHANGELOG_ADMIN.md](CHANGELOG_ADMIN.md)
- [DEPLOY_GUIDE.md](DEPLOY_GUIDE.md)
- [INSTRUCTIONS_ENV.md](INSTRUCTIONS_ENV.md)
- [LOG.md](cach/LOG.md)
- [plan.md](cach/plan.md)
- [AMVERA_OPERATIONS.md](docs/AMVERA_OPERATIONS.md)
- [Analogs.md](docs/Analogs.md)
- [Free_Hosting_Guide.md](docs/Free_Hosting_Guide.md)
- [Status_Report.md](docs/Status_Report.md)
- [User_Agreement.md](docs/User_Agreement.md)
- [README.md](front/README.md)
- [Политика конфиденциальности персональных данных.md](%D0%AD%D0%BA%D1%81%D0%BF%D0%BB.%20%D0%B4%D0%BE%D0%BA/%D0%9F%D0%BE%D0%BB%D0%B8%D1%82%D0%B8%D0%BA%D0%B0%20%D0%BA%D0%BE%D0%BD%D1%84%D0%B8%D0%B4%D0%B5%D0%BD%D1%86%D0%B8%D0%B0%D0%BB%D1%8C%D0%BD%D0%BE%D1%81%D1%82%D0%B8%20%D0%BF%D0%B5%D1%80%D1%81%D0%BE%D0%BD%D0%B0%D0%BB%D1%8C%D0%BD%D1%8B%D1%85%20%D0%B4%D0%B0%D0%BD%D0%BD%D1%8B%D1%85.md)
- [Пользовательское соглашение.md](%D0%AD%D0%BA%D1%81%D0%BF%D0%BB.%20%D0%B4%D0%BE%D0%BA/%D0%9F%D0%BE%D0%BB%D1%8C%D0%B7%D0%BE%D0%B2%D0%B0%D1%82%D0%B5%D0%BB%D1%8C%D1%81%D0%BA%D0%BE%D0%B5%20%D1%81%D0%BE%D0%B3%D0%BB%D0%B0%D1%88%D0%B5%D0%BD%D0%B8%D0%B5.md)
