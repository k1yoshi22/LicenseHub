<div align="center">

# LicenseHub

**Платформа управления цифровыми сертификатами**  
**Цифрлық сертификаттарды басқару платформасы**

![Python](https://img.shields.io/badge/Python-3.13-16865b) ![Flask](https://img.shields.io/badge/Backend-Flask-16865b) ![SQLite](https://img.shields.io/badge/Database-SQLite-16865b)
[![CI](https://github.com/k1yoshi22/LicenseHub/actions/workflows/ci.yml/badge.svg)](https://github.com/k1yoshi22/LicenseHub/actions/workflows/ci.yml)
[![PM](https://github.com/k1yoshi22/LicenseHub/actions/workflows/pm-report.yml/badge.svg)](https://github.com/k1yoshi22/LicenseHub/actions/workflows/pm-report.yml)

[Функциональность](#функциональность) · [Архитектура](#архитектура) · [Команда](#команда) · [Лабораторные работы](#лабораторные-работы)

</div>

## О проекте / Жоба туралы

LicenseHub объединяет управление заявками на цифровые сертификаты, тарифами, проверкой сертификатов и административными операциями в едином веб-интерфейсе. Проект разработан в рамках дисциплины «Управление IT-проектами».

LicenseHub цифрлық сертификаттарға өтінім беру, тарифтерді басқару, сертификаттарды тексеру және әкімшілік операцияларды бір веб-интерфейсте біріктіреді.

## Функциональность

| Модуль | Возможности / Мүмкіндіктер |
|---|---|
| Личный кабинет | Регистрация, авторизация, профиль / Тіркелу, кіру, профиль |
| Сертификаты | SSL/TLS, Code Signing, Document Signing, Private CA |
| Заявки | CSR, рассмотрение администратором / Өтінімді қарастыру |
| Документы | CRT, PDF, QR-проверка / QR арқылы тексеру |
| Тарифы | Free, Professional, Enterprise |
| Администрирование | Клиенты, заявки, статистика / Клиенттер, өтінімдер, статистика |
| ИИ | Groq API, помощь пользователю / Пайдаланушыға көмек |
| Интерфейс | RU / KK / EN, адаптивность, светлая и тёмная темы |

## Архитектура

```mermaid
flowchart LR
    U[Клиент / Клиент] --> F[Frontend]
    A[Администратор] --> F
    F --> B[Flask Backend]
    B --> D[(SQLite)]
    B --> C[CSR / Certificates]
    B --> G[Groq API]
    C --> Q[PDF / CRT / QR]
```

Концептуальная схема: интерфейс взаимодействует с серверной логикой, хранилищем и сервисами обработки сертификатов. Сыртқы сенімді CA және реальные платежи не подразумеваются этой схемой.

## Процесс работы / Жұмыс үдерісі

```mermaid
flowchart TD
    A[Выбор сертификата] --> B[Создание CSR]
    B --> C[Подача заявки]
    C --> D{Рассмотрение}
    D -->|Одобрено| E[Оформление сертификата]
    D -->|Отклонено| F[Уведомление клиента]
    E --> G[Получение документа]
    G --> H[QR-проверка]
```

## Команда

| Участник | Роль | Лабораторные | Issues |
|---|---|---|---:|
| [Саят](https://github.com/k1yoshi22) | Backend Developer | 1–5 | 14 |
| [Маржан](https://github.com/marzhand) | Frontend Developer | 6–9 | 12 |
| [Файза](https://github.com/faizabaidulla) | QA / Security | 10–12 | 12 |
| [Диас](https://github.com/diasaimanov-collab) | Team Lead / PM | 13–15 | 8 |

## Результаты проекта / Жоба нәтижелері

| Показатель | Результат на 04.12.2026 |
|---|---:|
| Лабораторные в репозитории | 15/15 |
| Закрытые Issues | 46/46 |
| Участники | 4 |
| Коммиты на момент проверки | 42 |
| Настроенные workflows | 2 |

```mermaid
pie showData
    title Распределение Issues
    "Backend" : 14
    "Frontend" : 12
    "QA / Security" : 12
    "Team Lead" : 8
```

Закрытие Issues отражает состояние трекера, а не независимую оценку качества продукта.

## CI/CD и PM Automation

```mermaid
flowchart LR
    P[Git push] --> T[Tests]
    P --> S[Security]
    P --> D[Docker staging]
    M[Manual / scheduled run] --> I[GitHub Issues]
    I --> R[PM report]
    R --> A[Artifacts]
```

- [LicenseHub CI](https://github.com/k1yoshi22/LicenseHub/actions/workflows/ci.yml) — технические проверки.
- [PM Automation](https://github.com/k1yoshi22/LicenseHub/actions/workflows/pm-report.yml) — автоматизация управленческой отчётности.
- Первый успешный запуск PM Automation: 10 секунд, 04.12.2026.

## Лабораторные работы

Материалы на русском и казахском языках / Орыс және қазақ тілдеріндегі материалдар.

| № | Раздел / Бөлім | Материалы |
|---:|---|---|
| 01 | Основы управления IT-проектами | [Открыть / Ашу](reports/lab01/) |
| 02 | Устав и бизнес-кейс | [Открыть / Ашу](reports/lab02/) |
| 03 | Стейкхолдеры и коммуникации | [Открыть / Ашу](reports/lab03/) |
| 04 | Требования и бэклог | [Открыть / Ашу](reports/lab04/) |
| 05 | WBS и планирование | [Открыть / Ашу](reports/lab05/) |
| 06 | Вероятностная оценка сроков | [Открыть / Ашу](reports/lab06/) |
| 07 | Риски и безопасность | [Открыть / Ашу](reports/lab07/) |
| 08 | SLA и экономика | [Открыть / Ашу](reports/lab08/) |
| 09 | Метрики потока | [Открыть / Ашу](reports/lab09/) |
| 10 | CI/CD и DORA | [Открыть / Ашу](reports/lab10/) |
| 11 | Тестирование и UAT | [Открыть / Ашу](reports/lab11/) |
| 12 | Оценка ИИ-функции | [Открыть / Ашу](reports/lab12/) |
| 13 | Автоматизация PM | [Открыть / Ашу](reports/lab13/) |
| 14 | WSJF и дашборд | [Открыть / Ашу](reports/lab14/) |
| 15 | Защита и портфолио | [Открыть / Ашу](reports/lab15/) |

## Структура репозитория

```text
LicenseHub/
├── backend/
├── frontend/
├── reports/
│   └── lab01 ... lab15
├── tests/
└── .github/workflows/
    ├── ci.yml
    └── pm-report.yml
```

## Навигация / Навигация

[Исходный код](https://github.com/k1yoshi22/LicenseHub) · [Issues](https://github.com/k1yoshi22/LicenseHub/issues) · [Actions](https://github.com/k1yoshi22/LicenseHub/actions) · [Отчёты](reports/)

---
<div align="center">LicenseHub · Управление IT-проектами · 2026</div>
