# Load Balancing - Elite Imports

## Algoritmo: least_conn

O `least_conn` direciona cada nova requisição para a instância com o **menor número de conexões ativas** no momento.

Ideal para APIs com tempos de resposta variáveis (ex: consultas pesadas vs. health checks rápidos), evitando sobrecarregar uma instância enquanto outras estão ociosas.

```
upstream backend_api {
    least_conn;
    server backend1:5000 max_fails=3 fail_timeout=30s;
    server backend2:5000 max_fails=3 fail_timeout=30s;
    server backend3:5000 max_fails=3 fail_timeout=30s;
}
```

## Failover Automático

1. Nginx tenta conectar ao backend selecionado
2. Se falhar, incrementa o contador `max_fails` da instância
3. Após 3 falhas, a instância é marcada como **unavailable** por 30s
4. O Nginx redireciona automaticamente para as instâncias saudáveis
5. Após `fail_timeout`, a instância é testada novamente

## Testando a Distribuição de Carga

```bash
# Ver qual instância responde cada requisição
for i in {1..9}; do
  curl -sk https://localhost/api/info | python3 -c "import sys,json; d=json.load(sys.stdin); print(f'Instância: {d[\"instance_id\"]}')"
done
```

Saída esperada (distribuição entre as 3 instâncias):
```
Instância: 1
Instância: 2
Instância: 3
Instância: 1
...
```

## Testando Failover

```bash
# Parar uma instância
docker stop ecommerce-backend1

# Verificar que as outras assumem
for i in {1..6}; do
  curl -sk https://localhost/api/info | python3 -c "import sys,json; d=json.load(sys.stdin); print(f'Instância: {d[\"instance_id\"]}')"
done
# Resultado: apenas instâncias 2 e 3

# Restaurar
docker start ecommerce-backend1
```

## Header de Rastreamento

Cada resposta da API inclui o header `X-Upstream-Addr` com o endereço da instância que respondeu:

```bash
curl -sk -I https://localhost/api/info | grep X-Upstream-Addr
# X-Upstream-Addr: 172.18.0.3:5000
```

## Monitoramento

```bash
# Métricas do Nginx
curl http://localhost/nginx-status

# Logs com info de upstream
docker-compose logs nginx --tail=20

# Status de todas as instâncias
curl -sk https://localhost/api/status
```
