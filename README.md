# API de Email Descartável

Uma API simples para gerar e gerenciar emails temporários.

## Instalação

```bash
pip install -r requirements.txt
```

## Execução

```bash
python app.py
```

A API estará disponível em `http://localhost:5000`

## Endpoints

### 1. Gerar Email Temporário
- **POST** `/api/email/generate`
- Gera um novo email temporário válido por 1 hora

**Resposta:**
```json
{
  "id": "abc12345",
  "email": "abc12345@tempmail.com",
  "expires_at": "2024-01-01T15:00:00",
  "created_at": "2024-01-01T14:00:00"
}
```

### 2. Listar Mensagens
- **GET** `/api/email/{email_id}/messages`
- Obtém todas as mensagens de um email

**Resposta:**
```json
{
  "email": "abc12345@tempmail.com",
  "messages": [
    {
      "id": "msg-uuid",
      "from": "sender@example.com",
      "subject": "Assunto",
      "body": "Corpo da mensagem",
      "received_at": "2024-01-01T14:30:00"
    }
  ],
  "count": 1
}
```

### 3. Simular Recebimento (Para Testes)
- **POST** `/api/email/{email_id}/send`
- Simula o recebimento de uma mensagem

**Body:**
```json
{
  "from": "test@example.com",
  "subject": "Teste",
  "body": "Mensagem de teste"
}
```

### 4. Deletar Email
- **DELETE** `/api/email/{email_id}`
- Remove um email temporário

### 5. Listar Todos os Emails
- **GET** `/api/emails`
- Lista todos os emails temporários ativos

## Exemplo de Uso

```bash
# Gerar email
curl -X POST http://localhost:5000/api/email/generate

# Enviar mensagem de teste
curl -X POST http://localhost:5000/api/email/abc12345/send \
  -H "Content-Type: application/json" \
  -d '{"subject": "Teste", "body": "Mensagem de teste"}'

# Verificar mensagens
curl http://localhost:5000/api/email/abc12345/messages
```