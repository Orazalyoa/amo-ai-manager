<div align="center">

# 🤖 AI-менеджер для amoCRM

**Нейросеть, которая сама отвечает клиентам в чатах amoCRM, квалифицирует лиды и двигает сделки по воронке**

![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![amoCRM](https://img.shields.io/badge/amoCRM-API_v4-1E88E5?style=for-the-badge)
![OpenAI](https://img.shields.io/badge/OpenAI-GPT-412991?style=for-the-badge&logo=openai&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-purple?style=for-the-badge)

</div>

---

## ✨ Что умеет

- 💬 **Отвечает клиентам 24/7** в WhatsApp, Telegram, Instagram и других чатах, подключённых к amoCRM
- 🎯 **Квалифицирует лиды**: сам выясняет потребность, бюджет и сроки
- 📈 **Двигает сделки** по этапам воронки: «Квалифицирован» → «Встреча» → «Отказ»
- 📅 **Договаривается о встрече** и фиксирует дату в примечании
- 🙋 **Передаёт сделку человеку**, если вопрос сложный или клиент просит менеджера, и после этого молчит
- 🧠 **Помнит весь диалог** по каждой сделке
- 📝 **Оставляет менеджеру короткое резюме** прямо в карточке сделки

## ⚙️ Как это работает

```mermaid
graph LR
    A[Клиент пишет в чат] --> B[amoCRM вебхук]
    B --> C[AI-менеджер]
    C --> D[GPT решает: ответ + этап]
    D --> E[Ответ в поле сделки]
    E --> F[Salesbot отправляет клиенту]
    D --> G[Сделка двигается по воронке]
```

Агент не требует регистрации своего канала чатов: ответ пишется в поле сделки, а стандартный Salesbot amoCRM отправляет его клиенту в тот же мессенджер.

---

## 🚀 Быстрый старт

### 1. Подготовка в amoCRM

1. **Интеграция**: *Настройки → Интеграции → Создать интеграцию* (внешняя/приватная). Во вкладке «Ключи и доступы» сгенерируйте **долгосрочный токен** → `AMO_TOKEN`.
2. **Поле для ответа**: *Настройки → Поля → Сделки* — создайте текстовое поле «AI ответ». Его ID → `AMO_REPLY_FIELD_ID`.
3. **Salesbot**: создайте бота с одним шагом «Отправить сообщение» и текстом `{{lead.cf.ID_ПОЛЯ}}` (подставьте ID поля из п. 2). ID бота → `AMO_SALESBOT_ID`.
4. **ID этапов воронки** (по желанию) → `STATUS_QUALIFIED`, `STATUS_MEETING`, `STATUS_HANDOFF`, `STATUS_LOST`. На этапах «Встреча», «Менеджер» и «Отказ» агент молчит, дальше работает человек.
5. **Вебхук**: *Настройки → Интеграции → Web-хуки* — адрес `https://ваш-сервер/webhook/amocrm?key=WEBHOOK_SECRET`, событие «Входящее сообщение».

### 2. Запуск

```bash
git clone https://github.com/Orazalyoa/amo-ai-manager.git
cd amo-ai-manager
cp .env.example .env    # заполните своими данными
docker compose up -d
```

Без Docker:

```bash
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### 3. Настройка под ваш бизнес

В [`prompts/seller.md`](prompts/seller.md) уже заполнена инструкция продавца для [Sergek AI](https://sergek-ai.netlify.app): услуги, цены, правила общения. Замените на данные своей компании, агент говорит только то, что там написано.

---

## 📁 Структура

```
amo-ai-manager/
├── app/
│   ├── main.py       # вебхук и логика обработки сообщения
│   ├── ai.py         # запрос к GPT: ответ + этап сделки
│   ├── amo.py        # клиент amoCRM API v4
│   ├── store.py      # история диалогов (SQLite)
│   └── config.py     # настройки из .env
├── prompts/
│   └── seller.md     # инструкция для AI-продавца
├── Dockerfile
└── docker-compose.yml
```

## 🔧 Переменные окружения

| Переменная | Описание |
|---|---|
| `AMO_SUBDOMAIN` | поддомен аккаунта: `yourcompany` из `yourcompany.amocrm.ru` |
| `AMO_DOMAIN` | `amocrm.ru` или `kommo.com` |
| `AMO_TOKEN` | долгосрочный токен интеграции |
| `AMO_REPLY_FIELD_ID` | ID поля «AI ответ» |
| `AMO_SALESBOT_ID` | ID Salesbot, который отправляет ответ |
| `STATUS_*` | ID этапов воронки |
| `OPENAI_API_KEY` | ключ OpenAI |
| `OPENAI_MODEL` | модель, по умолчанию `gpt-4o-mini` |
| `OPENAI_BASE_URL` | для совместимых API (необязательно) |
| `WEBHOOK_SECRET` | секрет в адресе вебхука |

---

## 🗺️ Планы

- [ ] Поддержка Bitrix24
- [ ] Реактивация «уснувших» клиентов
- [ ] Запись на встречу в Google Календарь
- [ ] Веб-панель со статистикой диалогов

## 📄 Лицензия

[MIT](LICENSE) © 2026 Orazaly

<div align="center">

**Если проект пригодился, поставьте ⭐**

Сделано **Orazaly** · [Sergek AI](https://sergek-ai.netlify.app) — внедрение ИИ в бизнес

</div>
