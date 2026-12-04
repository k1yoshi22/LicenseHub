# Выполнять локально из корня проекта; требует Docker.
# Сохраните отчеты в reports/lab07 после проверки отсутствия секретов.
docker run --rm -v "${PWD}:/src" aquasec/trivy:latest fs --format json --output /src/reports/lab07/trivy_results.json /src
docker run --rm -v "${PWD}:/src" zricethezav/gitleaks:latest detect --source /src --report-format json --report-path /src/reports/lab07/gitleaks_results.json --verbose
# НЕ коммитить необработанные отчеты, если они содержат значения секретов.
