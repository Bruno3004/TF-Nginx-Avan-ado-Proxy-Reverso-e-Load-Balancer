# Configuração Nginx - Elite Imports

## nginx.conf

### Log Format Customizado
```
log_format upstream_log '... upstream=$upstream_addr upstream_status=$upstream_status upstream_rt=$upstream_response_time';
```
Registra qual instância backend atendeu cada requisição, status e tempo de resposta.

### Gzip Compression
Habilitado para `text/plain`, `text/css`, `application/json`, `application/javascript` e `text/xml`.  
Reduz o tamanho das respostas em até 70%.

### Rate Limiting
| Zona | Limite | Uso |
|------|--------|-----|
| `api_limit` | 10 req/s | Endpoints `/api/` |
| `general_limit` | 30 req/s | Frontend e admin |

Burst de 20 requisições com `nodelay` para absorver picos sem rejeitar imediatamente.

---

## load-balancer.conf

### Upstream `backend_api`
- Algoritmo: `least_conn` — direciona para a instância com menos conexões ativas
- `max_fails=3`: marca instância como indisponível após 3 falhas consecutivas
- `fail_timeout=30s`: tempo de espera antes de tentar a instância novamente
- `keepalive 32`: mantém 32 conexões persistentes com os backends

### Proxy Headers
| Header | Valor | Finalidade |
|--------|-------|-----------|
| `X-Real-IP` | `$remote_addr` | IP real do cliente |
| `X-Forwarded-For` | `$proxy_add_x_forwarded_for` | Cadeia de proxies |
| `X-Forwarded-Proto` | `$scheme` | Protocolo original (http/https) |
| `X-Upstream-Addr` | `$upstream_addr` | Instância que respondeu |

### Timeouts
- `proxy_connect_timeout 10s`: tempo máximo para conectar ao backend
- `proxy_send_timeout 30s`: tempo máximo para enviar dados
- `proxy_read_timeout 30s`: tempo máximo para receber resposta

### Virtual Hosts / Locations
| Location | Destino | Descrição |
|----------|---------|-----------|
| `/` | `/usr/share/nginx/html/frontend` | Loja virtual estática |
| `/api/` | `upstream backend_api` | API com load balancing |
| `/admin/` | `/usr/share/nginx/html/admin` | Painel administrativo |
| `/nginx-status` | `stub_status` | Métricas do Nginx |
| `/health` | Resposta inline | Health check global |

### SSL Termination
O Nginx encerra o SSL e repassa HTTP simples para os backends internos.  
Certificado self-signed gerado com OpenSSL (válido 365 dias).

### ssl.conf
- `ssl_session_cache shared:SSL:10m`: cache de sessões SSL compartilhado
- `HSTS`: força HTTPS por 1 ano com `includeSubDomains`
- Headers de segurança: `X-Frame-Options`, `X-Content-Type-Options`
