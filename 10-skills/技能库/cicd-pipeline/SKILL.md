---
name: cicd-pipeline
description: '用 GitHub Actions 创建、调试、管理 CI/CD 流水线：自动化测试、部署、发布、工作流。覆盖工作流语法、Docker 构建、密钥管理、缓存、矩阵构建。触发：CI/CD、流水线、GitHub Actions、自动化部署。'
license: MIT
default-enabled: true
---

# CI/CD Pipeline (GitHub Actions)

## Quick Start

```yaml
name: CI
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
      - run: pip install -r requirements.txt
      - run: pytest
```

## Workflow Patterns

### Docker Build & Push
```yaml
name: Docker
on:
  push:
    branches: [main]
    tags: ["v*"]
jobs:
  build:
    runs-on: ubuntu-latest
    permissions:
      packages: write
    steps:
      - uses: actions/checkout@v4
      - uses: docker/setup-buildx-action@v3
      - uses: docker/login-action@v3
        with:
          registry: ghcr.io
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}
      - uses: docker/build-push-action@v6
        with:
          push: true
          tags: ghcr.io/${{ github.repository }}:latest
          cache-from: type=gha
          cache-to: type=gha,mode=max
```

### Multi-Environment Deploy
```yaml
deploy-staging:
  needs: test
  if: github.ref == 'refs/heads/develop'
  environment: staging
  steps: ...

deploy-prod:
  needs: test
  if: github.ref == 'refs/heads/main'
  environment: production
  steps: ...
```

## Caching Strategy

| Language | Cache Key |
|----------|-----------|
| Python | `pip-${{ hashFiles('requirements.txt') }}` |
| Node | `npm-${{ hashFiles('package-lock.json') }}` |
| Go | `go-${{ hashFiles('go.sum') }}` |

## Secrets Management
- Never hardcode in YAML: use `${{ secrets.NAME }}`
- Production env: require approval + protected branches
- Document required secrets in repo README

## Anti-Patterns
- Deploy jobs before stable tests pass → gate with `needs: test`
- Missing branch protection on prod → require `environment: production`
- Forgetting cache keys → every build reinstalls from scratch