# Лабораторная работа №10 / Зертханалық жұмыс №10

[Русский](#русский) · [Қазақша](#қазақша) · [Материалы / Материалдар](#материалы--материалдар)

Проект / Жоба: **LicenseHub** — система управления цифровыми сертификатами / цифрлық сертификаттарды басқару жүйесі.

## Русский

№10. CI/CD, DORA и релиз

LicenseHub — QA/Security — faizabaidulla

Конвейер включает Ruff, pytest, покрытие, Trivy, архив и Docker /health.

Порог покрытия 50% из образца не включён как блокирующий до измерения исходного покрытия.

DORA: сценарий 8 поставок за 28 дней; 2 в неделю, 1,65 ч, 12,5%, 0,75 ч.

Релиз: проверить CI, SHA, резерв SQLite и /health; при сбое вернуть предыдущий образ, проверить резерв, эскалация PM через 10 минут, RTO 30 минут.

Защита main через PR и одно одобрение — предлагаемая политика, не подтверждённая настройка.

### Результаты / Қорытынды

04.12.2026, запуск №5, коммит 03249eb, автор faizabaidulla: Success, 48 секунд. check — 17 с, security — 21 с, staging — 22 с. Два артефакта, три предупреждения Node.js, ошибок нет. Trivy обновлён до v0.36.0, добавлен Dockerfile, настроены повторные запросы /health. Из пяти запусков один успешный; это статистика CI, не показатель отказов production DORA.

| Job | Status | Time (s) |
| --- | --- | --- |
| check | Success | 17 |
| security | Success | 21 |
| staging | Success | 22 |

## Қазақша

№10. CI/CD, DORA және релиз

LicenseHub — QA/Security — faizabaidulla

Конвейер Ruff, pytest, қамту, Trivy, архив және Docker /health тексерістерін қамтиды.

50% қамту шегі бастапқы өлшеуден кейін енгізіледі.

DORA есептік сценарийі: 28 күнде 8 жеткізу, аптасына 2, 1,65 сағат, 12,5%, 0,75 сағат.

Релиз алдында CI, SHA, SQLite көшірмесі тексеріледі.

Ақауда алдыңғы нұсқа қалпына келтіріледі; RTO 30 минут.

PR және бір мақұлдау саясаты ұсынылған.

### Результаты / Қорытынды

04.12.2026, №5 іске қосу, 03249eb коммиті, автор faizabaidulla: Success, 48 секунд. check — 17 с, security — 21 с, staging — 22 с. Екі артефакт, Node.js бойынша үш ескерту, қате жоқ. Trivy v0.36.0 нұсқасына жаңартылды, Dockerfile қосылды, /health қайталама сұраулары бапталды. Бес іске қосудың біреуі сәтті; бұл CI статистикасы, production DORA көрсеткіші емес.

| Job | Status | Time (s) |
| --- | --- | --- |
| check | Success | 17 |
| security | Success | 21 |
| staging | Success | 22 |

## Материалы / Материалдар

- [Dockerfile](Dockerfile)
- [ci_runs.csv](ci_runs.csv)
- [ci_success.png](ci_success.png)
- [collect_runs.ps1](collect_runs.ps1)
- [dora.csv](dora.csv)
- [dora.py](dora.py)
- [lab10_KK.docx](lab10_KK.docx)
- [lab10_RU.docx](lab10_RU.docx)

## Результаты и исходные данные / Нәтижелер және бастапқы деректер

### ci_runs

| run | status | duration_s | detail |
| --- | --- | --- | --- |
| 1 | Failure | 25 | Trivy: отсутствующий тег |
| 2 | Failure | 18 | setup-trivy: отсутствующий тег |
| 3 | Failure | 40 | Dockerfile отсутствовал |
| 4 | Failure | 48 | curl: connection reset |
| 5 | Success | 48 | check 17s; security 21s; staging 22s |

### dora

| metric | value | basis |
| --- | --- | --- |
| Deployment frequency | 2/week | Учебный сценарий |
| Lead time | 1.65 h | Учебный сценарий |
| Change failure rate | 12.5% | Учебный сценарий |
| Recovery time | 0.75 h | Учебный сценарий |

![ci_success](ci_success.png)

Источник / Дереккөз: [LicenseHub](https://github.com/k1yoshi22/LicenseHub), отчёты и материалы данной лабораторной / осы зертханалық жұмыстың есептері мен материалдары.
