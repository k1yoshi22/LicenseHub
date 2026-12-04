<div align="center">

# LicenseHub — платформа управления цифровыми сертификатами

### Информационная система управления цифровыми сертификатами

**Командный IT-проект · ЕНУ имени Л. Н. Гумилёва · АЖ-47 и АЖ-49 · 2026**

[![LicenseHub CI](https://github.com/k1yoshi22/LicenseHub/actions/workflows/ci.yml/badge.svg)](https://github.com/k1yoshi22/LicenseHub/actions/workflows/ci.yml)
[![PM Automation](https://github.com/k1yoshi22/LicenseHub/actions/workflows/pm-report.yml/badge.svg)](https://github.com/k1yoshi22/LicenseHub/actions/workflows/pm-report.yml)
[![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-3.x-18885b?logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![SQLite](https://img.shields.io/badge/Database-SQLite-14835b?logo=sqlite&logoColor=white)](https://www.sqlite.org/)
[![Labs](https://img.shields.io/badge/Лабораторные-15%2F15-16865b)](reports/lab15/README.md)
[![Issues](https://img.shields.io/badge/Issues-46%2F46_закрыты-16865b)](https://github.com/k1yoshi22/LicenseHub/issues?q=is%3Aissue+is%3Aclosed)

**Система для управления цифровыми сертификатами, заявками, тарифами, проверкой SSL/TLS, документами и административными процессами.**

[О проекте](#о-проекте) · [Лабораторные №1–15](#портфолио-лабораторных-работ) · [Запуск](#быстрый-запуск) · [Архитектура](#архитектура) · [Результаты](#проверенные-результаты) · [Команда](#участники-и-ответственность)

</div>

---

## О проекте

**LicenseHub** — учебная веб-платформа, в которой клиент может выбрать продукт, сформировать CSR, подать заявку, ознакомиться со статусом, работать с сертификатами и проверять документы. Администратор рассматривает заявки, управляет клиентами и отслеживает показатели системы. Дополнительно доступны ИИ-ассистент и инструменты проверки безопасности.

**Основная цель:** объединить подачу заявок, проверку, хранение и управление цифровыми сертификатами в одной системе. Поддерживаются роли клиента и администратора, а также русский, казахский и английский языки интерфейса.

| Параметр | Значение |
|---|---|
| Дисциплина | Управление IT-проектами |
| Учебное заведение | Евразийский национальный университет имени Л. Н. Гумилёва |
| Команда | 4 участника: серверная часть, интерфейс, качество и безопасность, руководство проектом |
| Модель работы | Командная разработка, GitHub Issues, CI/CD и PM-автоматизация |
| Серверная часть | Python 3.13, Flask 3.x |
| Хранилище | SQLite |
| Интерфейс | HTML / CSS / JavaScript, RU / KK / EN |
| ИИ-интеграция | Groq API |
| Портфолио | [15 лабораторных работ](reports/lab15/README.md) |

---

## Портфолио лабораторных работ

Все записи ведут на **существующие файлы в этом репозитории**. В каждой папке находятся README и отчёты на русском и казахском языках.

| № | Тема и ключевой артефакт | Документация | Отчёты |
|:--:|---|---|---|
| **01** | Анализ рынка труда, компетенции, кейс ИТ-проекта | [README](reports/lab01/README.md) | [RU](reports/lab01/lab01_RU.docx) · [KK](reports/lab01/lab01_KK.docx) |
| **02** | Модель поставки и решение ADR-001 | [README](reports/lab02/README.md) · [ADR](reports/lab02/ADR-001.md) | [RU](reports/lab02/lab02_RU.docx) · [KK](reports/lab02/lab02_KK.docx) |
| **03** | Бизнес-кейс, TCO/ROI и финансовая модель | [README](reports/lab03/README.md) · [Excel](reports/lab03/finmodel.xlsx) | [RU](reports/lab03/lab03_RU.docx) · [KK](reports/lab03/lab03_KK.docx) |
| **04** | Стейкхолдеры, интервью, карта пользовательских историй и список задач | [README](reports/lab04/README.md) | [RU](reports/lab04/lab04_RU.docx) · [KK](reports/lab04/lab04_KK.docx) |
| **05** | WBS, зависимости, релизы и RACI | [README](reports/lab05/README.md) · [Зависимости](reports/lab05/dependencies.md) | [RU](reports/lab05/lab05_RU.docx) · [KK](reports/lab05/lab05_KK.docx) |
| **06** | Коллективная оценка задач и прогноз Монте-Карло | [README](reports/lab06/README.md) · [Notebook](reports/lab06/monte_carlo.ipynb) · [График](reports/lab06/forecast_histogram.png) | [RU](reports/lab06/lab06_RU.docx) · [KK](reports/lab06/lab06_KK.docx) |
| **07** | RAID, риски, угрозы, меры безопасности | [README](reports/lab07/README.md) · [Риски CSV](reports/lab07/RAID_risks.csv) · [RAID](reports/lab07/RAID_log.md) | [RU](reports/lab07/lab07_RU.docx) · [KK](reports/lab07/lab07_KK.docx) |
| **08** | SoW, SLA/SLO, бюджет | [README](reports/lab08/README.md) · [Бюджет](reports/lab08/budget_12_months.xlsx) · [SLA](reports/lab08/SLA_SLO.md) | [RU](reports/lab08/lab08_RU.docx) · [KK](reports/lab08/lab08_KK.docx) |
| **09** | Метрики потока и управление рабочим процессом | [README](reports/lab09/README.md) · [Метрики](reports/lab09/flow_metrics.py) · [График](reports/lab09/issue_created_closed_duration.png) | [RU](reports/lab09/lab09_RU.docx) · [KK](reports/lab09/lab09_KK.docx) |
| **10** | CI/CD, DORA, Docker и проверки безопасности | [README](reports/lab10/README.md) · [CI](.github/workflows/ci.yml) · [Скриншот](reports/lab10/ci_success.png) | [RU](reports/lab10/lab10_RU.docx) · [KK](reports/lab10/lab10_KK.docx) |
| **11** | Тесты, UAT, инциденты и инструкции восстановления | [README](reports/lab11/README.md) · [Тесты](tests/test_licensehub.py) · [UAT](reports/lab11/uat.csv) | [RU](reports/lab11/lab11_RU.docx) · [KK](reports/lab11/lab11_KK.docx) |
| **12** | Карточка ИИ-функции, набор оценки, стоимость | [README](reports/lab12/README.md) · [Набор оценки](reports/lab12/evals/) · [Стоимость](reports/lab12/cost.csv) | [RU](reports/lab12/lab12_RU.docx) · [KK](reports/lab12/lab12_KK.docx) |
| **13** | Автоматизация PM-процесса и верификация | [README](reports/lab13/README.md) · [Workflow](.github/workflows/pm-report.yml) · [Журнал](reports/lab13/verification.md) | [RU](reports/lab13/lab13_RU.docx) · [KK](reports/lab13/lab13_KK.docx) |
| **14** | WSJF, дашборд руководителя и статус-отчёт | [README](reports/lab14/README.md) · [HTML-дашборд](reports/lab14/dashboard.html) · [WSJF](reports/lab14/wsjf.csv) | [RU](reports/lab14/lab14_RU.docx) · [KK](reports/lab14/lab14_KK.docx) |
| **15** | Защита, портфолио, извлечённые уроки | [README](reports/lab15/README.md) · [Презентация](reports/lab15/defense.pptx) · [Уроки](reports/lab15/lessons.md) | [RU](reports/lab15/lab15_RU.docx) · [KK](reports/lab15/lab15_KK.docx) |

> Отчёты на русском и казахском языках доступны по соответствующим ссылкам в таблице.

---

## 🧩 Функциональные возможности

| Модуль | Что реализовано |
|---|---|
| **Аккаунты и роли** | Регистрация, вход, личный кабинет, разделение клиента и администратора |
| **Сертификаты** | SSL/TLS, Code Signing, Document Signing, Private CA |
| **CSR и заявки** | Формирование CSR, подача заявки, административное рассмотрение |
| **Файлы сертификатов** | Импорт, экспорт сертификатов, PDF и проверка через QR |
| **Тарифы** | Free, Professional, Enterprise; проверки доступности функций |
| **Проверка безопасности** | Проверка TLS, инспекция сертификатов, SHA-256 и контроль файлов |
| **Заказы** | Оформление операций и доступ к электронному чеку |
| **ИИ-ассистент** | Поддержка RU / KK / EN через Groq API |
| **Администрирование** | Управление пользователями, заявками и аналитикой |
| **Интерфейс и удобство использования** | Адаптивная верстка, светлая/тёмная тема, трёхъязычный интерфейс |

### Основной пользовательский сценарий

```mermaid
flowchart LR
    A["Регистрация / вход"] --> B["Продукт и тариф"]
    B --> C["Создание CSR"]
    C --> D["Подача заявки"]
    D --> E{"Решение администратора"}
    E -->|Одобрено| F["Получение сертификата"]
    E -->|Отклонено| G["Причина отказа"]
    F --> H["PDF / CRT / QR"]
```

---

## Архитектура

```mermaid
flowchart TB
    User["Клиент / Пользователь"] --> UI["Интерфейс: HTML / CSS / JS"]
    Admin["Администратор"] --> UI
    UI --> Flask["Сервер: Flask"]
    Flask --> SQLite[("SQLite: заявки, клиенты, заказы, сертификаты")]
    Flask --> Crypto["CSR / X.509 / PDF / QR"]
    Flask --> TLS["TLS + SHA-256 проверки"]
    Flask --> Groq["Groq API: ИИ-ассистент"]
    CI["GitHub Actions: CI"] --> Tests["Тесты / безопасность / Docker"]
    PM["GitHub Actions: PM"] --> Issues["GitHub Issues"]
    Issues --> Reports["Отчёт и графики"]
```

**Структура проекта:**

```text
LicenseHub/
├── backend/                 # Flask, SQLite, сертификаты, Groq
│   ├── app.py
│   ├── storage.py
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── templates/          # HTML-шаблоны
│   └── static/             # Стили и клиентские сценарии
├── tests/
│   └── test_licensehub.py  # Автоматические тесты
├── reports/
│   ├── lab01/ ... lab05/   # Серверная часть / управление проектом
│   ├── lab06/ ... lab09/   # Интерфейс / планирование
│   ├── lab10/ ... lab12/   # Качество и безопасность
│   └── lab13/ ... lab15/   # Руководство проектом
└── .github/workflows/
    ├── ci.yml
    └── pm-report.yml
```

---

## Быстрый запуск

**Windows / PowerShell:** необходимы Python и доступ к установке зависимостей.

```powershell
# Клонировать репозиторий с доступом к нему
git clone https://github.com/k1yoshi22/LicenseHub.git
cd LicenseHub

# Установить зависимости
python -m pip install -r .\backend\requirements.txt

# Запустить приложение
python .\backend\app.py
```

Затем открыть **http://127.0.0.1:5050/**. Локальный сервер запускается на порту `5050` согласно `backend/app.py`.

**Настройка Groq (по желанию):** пример переменных — [`.env.example`](backend/.env.example). Ключ хранится только локально или в секретах окружения; в GitHub его добавлять нельзя.

**Проверка состояния сервиса:** http://127.0.0.1:5050/health *(работает только после локального запуска)*.

---

## 🧪 Тестирование и автоматизация

В репозитории настроены два независимых процесса автоматизации. Их выполнение можно проверить напрямую:

| Процесс | Задача | Прямая ссылка |
|---|---|---|
| **LicenseHub CI** | Автотесты, проверка безопасности и проверка в Docker | [Настройки и история запусков](https://github.com/k1yoshi22/LicenseHub/actions/workflows/ci.yml) |
| **PM Automation** | Сводка задач, отчёт в Markdown и SVG-график | [Настройки и история запусков](https://github.com/k1yoshi22/LicenseHub/actions/workflows/pm-report.yml) |
| **Автоматические тесты** | Исходные тесты Flask и SQLite | [tests/test_licensehub.py](tests/test_licensehub.py) |
| **Подтверждение CI** | Снимок успешной проверки | [reports/lab10/ci_success.png](reports/lab10/ci_success.png) |
| **Подтверждение отчётности** | Снимок первого успешного запуска | [reports/lab13/actions_success.png](reports/lab13/actions_success.png) |

Запуск автотестов из корня репозитория:

```powershell
python -m pytest -v tests/test_licensehub.py
```

Сохранённый снимок успешного CI:

![LicenseHub CI — успешная проверка](reports/lab10/ci_success.png)

### Проверенные результаты

*Состояние на 4 декабря 2026 года.*

| Метрика | Значение | Источник |
|---|---:|---|
| **GitHub Issues** | **46 закрыто из 46** | [Закрытые задачи](https://github.com/k1yoshi22/LicenseHub/issues?q=is%3Aissue+is%3Aclosed) |
| **Лабораторные работы** | **15 / 15** | [Папка reports](reports/) |
| **Участники** | **4** | [История коммитов](https://github.com/k1yoshi22/LicenseHub/graphs/contributors) |
| **PM Automation №1** | **Успешно · 10 секунд** | [GitHub Actions](https://github.com/k1yoshi22/LicenseHub/actions/workflows/pm-report.yml) |
| **Основной CI** | **Успешные запуски** | [GitHub Actions](https://github.com/k1yoshi22/LicenseHub/actions/workflows/ci.yml) |
| **Автоматизированные процессы** | **2** | [Файлы автоматизации](.github/workflows/) |

> Закрытие задач показывает состояние трекера. Оно само по себе не доказывает прохождение пользовательского тестирования или фактическую продолжительность разработки. Расчётные финансовые и DORA-показатели отдельно отмечены в лабораторных отчётах.

### Распределение задач между участниками

```mermaid
pie showData
    title Закрытые задачи по исполнителям (46)
    "Серверная часть — Токтаров Саят" : 14
    "Интерфейс — Дларбек Маржан" : 12
    "Качество и безопасность — Байдулла Файза" : 12
    "Руководитель — Айманов Диас" : 8
```

---

## Участники и ответственность

| Участник | GitHub | Роль | Лабораторные | Задачи |
|---|---|---|---|---:|
| **Токтаров Саят** | [@k1yoshi22](https://github.com/k1yoshi22) | Разработчик серверной части | [№1–5](reports/lab01/README.md) | 14 |
| **Дларбек Маржан** | [@marzhand](https://github.com/marzhand) | Разработчик интерфейса | [№6–9](reports/lab06/README.md) | 12 |
| **Байдулла Файза** | [@faizabaidulla](https://github.com/faizabaidulla) | Инженер по качеству и безопасности | [№10–12](reports/lab10/README.md) | 12 |
| **Айманов Диас** | [@diasaimanov-collab](https://github.com/diasaimanov-collab) | Руководитель команды и проекта | [№13–15](reports/lab13/README.md) | 8 |

**Распределение ролей:** Серверная часть — API, данные и бизнес-логика; Интерфейс — интерфейс и локализация; Качество и безопасность — тесты, безопасность и CI/CD; Руководитель — координация, отчётность и итоговая защита.

```mermaid
flowchart TD
    PM["Айманов Диас · Руководитель"] --> BE["Токтаров Саят · Серверная часть"]
    PM --> FE["Дларбек Маржан · Интерфейс"]
    PM --> QA["Байдулла Файза · Качество и безопасность"]
    BE --> Product["LicenseHub"]
    FE --> Product
    QA --> Product
```

---

## 📈 Управленческие материалы и защита

- **Прогноз проекта:** [Монте-Карло, ЛЗ6](reports/lab06/monte_carlo.ipynb) и [распределение результатов](reports/lab06/forecast_cdf.png).
- **Риски и меры:** [Журнал RAID, ЛЗ7](reports/lab07/RAID_log.md) и [матрица рисков](reports/lab07/RAID_risks.csv).
- **Бюджет и обслуживание:** [финансовая модель, ЛЗ8](reports/lab08/budget_12_months.xlsx) и [SLA/SLO](reports/lab08/SLA_SLO.md).
- **Проверка качества:** [UAT, ЛЗ11](reports/lab11/uat.csv) и [автоматические тесты](tests/test_licensehub.py).
- **PM-отчёт:** [журнал верификации, ЛЗ13](reports/lab13/verification.md).
- **Портфель приоритетов:** [WSJF, ЛЗ14](reports/lab14/wsjf.csv) и [HTML-дашборд](reports/lab14/dashboard.html).
- **Защита:** [презентация PowerPoint, ЛЗ15](reports/lab15/defense.pptx), [извлечённые уроки](reports/lab15/lessons.md).

> HTML-дашборд открывается как исходный файл на GitHub. Для интерактивного просмотра следует скачать `dashboard.html` и открыть его локально в браузере.

---

<div align="center">

**LicenseHub · Информационная система управления цифровыми сертификатами**

[Код](backend/) · [Лабораторные](reports/) · [Issues](https://github.com/k1yoshi22/LicenseHub/issues) · [Actions](https://github.com/k1yoshi22/LicenseHub/actions) · [Презентация защиты](reports/lab15/defense.pptx)

*ЕНУ имени Л. Н. Гумилёва · АЖ-47 и АЖ-49 · 2026*

</div>
