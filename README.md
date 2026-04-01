# TF04 - E-commerce com Load Balancer Avançado

## Aluno

- **Nome:** Bruno Pereira dos Santos
- **RA:** 6324550
- **Curso:** Análise e Desenvolvimento de Sistemas

## Tema

Loja de carros importados de luxo — **Elite Imports**

## Arquitetura

- **Nginx:** Load balancer com SSL termination, rate limiting e gzip
- **Backend:** 3 instâncias Flask/Gunicorn para alta disponibilidade
- **Frontend:** Loja virtual estática (HTML/CSS/JS)
- **Admin:** Painel de monitoramento das instâncias

```
                    ┌─────────────────────────────┐
Cliente ──HTTPS──▶  │  Nginx (Load Balancer)       │
                    │  - SSL Termination            │
                    │  - Rate Limiting              │
                    │  - Gzip Compression           │
                    └──────────┬──────────────────┘
                               │ least_conn
              ┌────────────────┼────────────────┐
              ▼                ▼                ▼
        backend1:5000    backend2:5000    backend3:5000
        (Flask/Gunicorn) (Flask/Gunicorn) (Flask/Gunicorn)
```

## Funcionalidades Implementadas

- ✅ Load balancing com algoritmo `least_conn`
- ✅ Health checks com failover automático (`max_fails=3 fail_timeout=30s`)
- ✅ SSL/TLS com certificado self-signed
- ✅ Rate limiting (`10 req/s` na API, `30 req/s` geral)
- ✅ Logs detalhados com `upstream_addr`, `upstream_status` e `upstream_response_time`
- ✅ Compressão gzip
- ✅ Virtual hosts (frontend `/`, API `/api/`, admin `/admin/`)
- ✅ Headers de segurança (HSTS, X-Frame-Options, X-Content-Type-Options)
- ✅ Painel admin com monitoramento em tempo real

## Como Executar

### Pré-requisitos

- Docker e Docker Compose instalados
- OpenSSL (para gerar certificados)

### 1. Gerar Certificados SSL

**Linux/macOS:**

```bash
cd scripts && bash generate-ssl.sh
```

**Windows (PowerShell):**

```powershell
openssl req -x509 -nodes -days 365 -newkey rsa:2048 `
  -keyout nginx/ssl/key.pem `
  -out nginx/ssl/cert.pem `
  -subj "/C=BR/ST=SP/L=Sao Paulo/O=Elite Imports/CN=localhost"
```

### 2. Subir os Serviços

```bash
docker-compose up -d --build
docker-compose ps
```

### 3. Acessar

| Serviço          | URL                            |
| ---------------- | ------------------------------ |
| Frontend (HTTPS) | https://localhost              |
| API              | https://localhost/api/products |
| Admin            | https://localhost/admin/       |
| Nginx Status     | http://localhost/nginx-status  |
| Health Check     | http://localhost/health        |

> ⚠️ O navegador exibirá aviso de certificado self-signed — clique em "Avançado > Continuar".

## Endpoints da API

| Método | Endpoint             | Descrição                   |
| ------ | -------------------- | --------------------------- |
| GET    | `/api/health`        | Health check da instância   |
| GET    | `/api/info`          | ID da instância + timestamp |
| GET    | `/api/products`      | Lista todos os veículos     |
| GET    | `/api/products/<id>` | Detalhes de um veículo      |
| GET    | `/api/status`        | Métricas da instância       |

## Testes de Load Balancing

```bash
# Verificar distribuição entre as 3 instâncias
for i in {1..9}; do
  curl -sk https://localhost/api/info | python3 -c "import sys,json; d=json.load(sys.stdin); print('Instância:', d['instance_id'])"
done
```

## Teste de Failover

```bash
# Parar instância 1
docker stop ecommerce-backend1

# Confirmar que as outras assumem
curl -sk https://localhost/api/info

# Restaurar
docker start ecommerce-backend1
```

## Monitoramento

```bash
# Logs com upstream info
docker-compose logs nginx --tail=20

# Métricas do Nginx
curl http://localhost/nginx-status

# Status de todas as instâncias
docker-compose ps
```

## Encerrar

```bash
docker-compose down
```
