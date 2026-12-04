gh run list --workflow ci.yml --limit 100 --json databaseId,headSha,createdAt,updatedAt,conclusion,url | Set-Content -Encoding utf8 reports/lab10/ci_runs.json
