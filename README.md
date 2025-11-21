# TransFlow (prototype)

## Requisitos
- Docker & Docker Compose

## Como rodar
1. Copie `.env.example` para `.env` e ajuste se desejar.
2. Suba o ambiente:
   ```
   docker-compose up --build -d
   ```
3. Verifique containers:
   ```
   docker ps
   ```
4. Acesse o Swagger UI:
   - http://localhost:8000/docs
5. Painel RabbitMQ (management):
   - http://localhost:15672 (guest/guest)

## Endpoints principais
- POST /corridas — cadastra corrida (publica evento `corrida_finalizada` no broker)
- GET /corridas — lista corridas (lidas do MongoDB)
- GET /corridas/{forma_pagamento} — filtra por forma de pagamento
- GET /saldo/{motorista} — retorna saldo do motorista (lido do Redis)

## Teste end-to-end (fluxo assíncrono)
1. POST /corridas com payload JSON válido (use ponto decimal, ex: `10.99`).
2. Abra os logs do worker:
   ```
   docker-compose logs -f worker
   ```
   Você verá processamento da mensagem.
3. Cheque saldo do motorista: GET /saldo/{motorista}
4. Cheque corridas gravadas: GET /corridas
