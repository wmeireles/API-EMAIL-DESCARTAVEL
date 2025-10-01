import requests
import json
import time

BASE_URL = "http://localhost:5000"

def test_api():
    print("🧪 Testando API de Email Descartável\n")
    
    # 1. Gerar email temporário
    print("1. Gerando email temporário...")
    response = requests.post(f"{BASE_URL}/api/email/generate")
    if response.status_code == 200:
        email_data = response.json()
        email_id = email_data['id']
        email_address = email_data['email']
        print(f"✅ Email gerado: {email_address}")
        print(f"   ID: {email_id}")
        print(f"   Expira em: {email_data['expires_at']}\n")
    else:
        print("❌ Erro ao gerar email")
        return
    
    # 2. Enviar mensagem de teste
    print("2. Enviando mensagem de teste...")
    message_data = {
        "from": "teste@example.com",
        "subject": "Bem-vindo!",
        "body": "Esta é uma mensagem de teste para seu email temporário."
    }
    response = requests.post(
        f"{BASE_URL}/api/email/{email_id}/send",
        json=message_data
    )
    if response.status_code == 200:
        print("✅ Mensagem enviada com sucesso\n")
    else:
        print("❌ Erro ao enviar mensagem")
        return
    
    # 3. Verificar mensagens
    print("3. Verificando mensagens recebidas...")
    response = requests.get(f"{BASE_URL}/api/email/{email_id}/messages")
    if response.status_code == 200:
        messages_data = response.json()
        print(f"✅ {messages_data['count']} mensagem(s) encontrada(s)")
        for msg in messages_data['messages']:
            print(f"   De: {msg['from']}")
            print(f"   Assunto: {msg['subject']}")
            print(f"   Recebido em: {msg['received_at']}\n")
    else:
        print("❌ Erro ao verificar mensagens")
        return
    
    # 4. Listar todos os emails
    print("4. Listando todos os emails ativos...")
    response = requests.get(f"{BASE_URL}/api/emails")
    if response.status_code == 200:
        emails_data = response.json()
        print(f"✅ {emails_data['count']} email(s) ativo(s)")
        for email in emails_data['emails']:
            print(f"   {email['email']} - {email['message_count']} mensagem(s)\n")
    else:
        print("❌ Erro ao listar emails")
        return
    
    # 5. Deletar email
    print("5. Deletando email temporário...")
    response = requests.delete(f"{BASE_URL}/api/email/{email_id}")
    if response.status_code == 200:
        print("✅ Email deletado com sucesso")
    else:
        print("❌ Erro ao deletar email")

if __name__ == "__main__":
    try:
        test_api()
    except requests.exceptions.ConnectionError:
        print("❌ Erro: Não foi possível conectar à API.")
        print("   Certifique-se de que a API está rodando em http://localhost:5000")