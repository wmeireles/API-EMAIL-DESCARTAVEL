from flask import Flask, request, jsonify, render_template
import uuid
import time
import re
from datetime import datetime, timedelta
import threading

app = Flask(__name__)

@app.after_request
def after_request(response):
    response.headers.add('Access-Control-Allow-Origin', '*')
    response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
    response.headers.add('Access-Control-Allow-Methods', 'GET,PUT,POST,DELETE,OPTIONS')
    return response

@app.route('/api/email/generate', methods=['OPTIONS'])
def options_generate():
    return '', 200

# Configurações
DEFAULT_EXPIRY_HOURS = 1
MAX_EMAILS_PER_IP = 10
CLEANUP_INTERVAL = 300

# Armazenamento em memória
temp_emails = {}
ip_email_count = {}

class TempEmail:
    def __init__(self, expiry_hours=DEFAULT_EXPIRY_HOURS):
        self.id = str(uuid.uuid4())[:8]
        self.email = f"{self.id}@tempmail.com"
        self.created_at = datetime.now()
        self.expires_at = datetime.now() + timedelta(hours=expiry_hours)
        self.messages = []
        self.ip_address = request.remote_addr if request else None

@app.route('/')
def index():
    """Interface web"""
    return render_template('index.html')

@app.route('/api/email/generate', methods=['POST'])
def generate_email():
    """Gera um novo email temporário"""
    client_ip = request.remote_addr
    
    # Limite por IP
    if client_ip in ip_email_count and ip_email_count[client_ip] >= MAX_EMAILS_PER_IP:
        return jsonify({'error': 'Limite de emails por IP atingido'}), 429
    
    # Duração customizada
    data = request.get_json() if request.is_json else {}
    expiry_hours = data.get('expiry_hours', DEFAULT_EXPIRY_HOURS) if data else DEFAULT_EXPIRY_HOURS
    expiry_hours = min(max(expiry_hours, 0.1), 24)  # Entre 6min e 24h
    
    temp_email = TempEmail(expiry_hours)
    temp_emails[temp_email.id] = temp_email
    
    # Contabiliza email por IP
    ip_email_count[client_ip] = ip_email_count.get(client_ip, 0) + 1
    
    return jsonify({
        'id': temp_email.id,
        'email': temp_email.email,
        'expires_at': temp_email.expires_at.isoformat(),
        'created_at': temp_email.created_at.isoformat()
    })

@app.route('/api/email/<email_id>/messages', methods=['GET'])
def get_messages(email_id):
    """Obtém mensagens de um email temporário"""
    if email_id not in temp_emails:
        return jsonify({'error': 'Email não encontrado'}), 404
    
    temp_email = temp_emails[email_id]
    
    # Verifica se o email expirou
    if datetime.now() > temp_email.expires_at:
        del temp_emails[email_id]
        return jsonify({'error': 'Email expirado'}), 410
    
    return jsonify({
        'email': temp_email.email,
        'messages': temp_email.messages,
        'count': len(temp_email.messages)
    })

@app.route('/api/email/<email_id>/send', methods=['POST'])
def send_message(email_id):
    """Simula o recebimento de uma mensagem (para testes)"""
    if email_id not in temp_emails:
        return jsonify({'error': 'Email não encontrado'}), 404
    
    data = request.get_json()
    if not data or 'subject' not in data or 'body' not in data:
        return jsonify({'error': 'Subject e body são obrigatórios'}), 400
    
    # Validação de email
    sender_email = data.get('from', 'test@example.com')
    if not re.match(r'^[\w\.-]+@[\w\.-]+\.\w+$', sender_email):
        return jsonify({'error': 'Email do remetente inválido'}), 400
    
    temp_email = temp_emails[email_id]
    
    if datetime.now() > temp_email.expires_at:
        del temp_emails[email_id]
        return jsonify({'error': 'Email expirado'}), 410
    
    message = {
        'id': str(uuid.uuid4()),
        'from': sender_email,
        'subject': data['subject'][:200],  # Limite de caracteres
        'body': data['body'][:5000],       # Limite de caracteres
        'received_at': datetime.now().isoformat()
    }
    
    temp_email.messages.append(message)
    
    return jsonify({'message': 'Mensagem recebida', 'message_id': message['id']})

@app.route('/api/email/<email_id>', methods=['DELETE'])
def delete_email(email_id):
    """Deleta um email temporário"""
    if email_id not in temp_emails:
        return jsonify({'error': 'Email não encontrado'}), 404
    
    del temp_emails[email_id]
    return jsonify({'message': 'Email deletado com sucesso'})

@app.route('/api/emails', methods=['GET'])
def list_emails():
    """Lista todos os emails temporários ativos"""
    active_emails = []
    expired_ids = []
    
    for email_id, temp_email in temp_emails.items():
        if datetime.now() > temp_email.expires_at:
            expired_ids.append(email_id)
        else:
            active_emails.append({
                'id': temp_email.id,
                'email': temp_email.email,
                'created_at': temp_email.created_at.isoformat(),
                'expires_at': temp_email.expires_at.isoformat(),
                'message_count': len(temp_email.messages)
            })
    
    # Remove emails expirados
    for email_id in expired_ids:
        del temp_emails[email_id]
    
    return jsonify({'emails': active_emails, 'count': len(active_emails)})

@app.route('/api/debug', methods=['GET'])
def debug_info():
    """Debug: mostra todos os emails (ativos e expirados)"""
    debug_emails = []
    for email_id, temp_email in temp_emails.items():
        is_expired = datetime.now() > temp_email.expires_at
        debug_emails.append({
            'id': temp_email.id,
            'email': temp_email.email,
            'created_at': temp_email.created_at.isoformat(),
            'expires_at': temp_email.expires_at.isoformat(),
            'is_expired': is_expired,
            'message_count': len(temp_email.messages)
        })
    
    return jsonify({
        'total_emails': len(temp_emails),
        'emails': debug_emails,
        'current_time': datetime.now().isoformat()
    })

def cleanup_expired_emails():
    """Remove emails expirados periodicamente"""
    while True:
        expired_ids = []
        for email_id, temp_email in temp_emails.items():
            if datetime.now() > temp_email.expires_at:
                expired_ids.append(email_id)
        
        for email_id in expired_ids:
            del temp_emails[email_id]
        
        time.sleep(CLEANUP_INTERVAL)

# Inicia thread de limpeza
cleanup_thread = threading.Thread(target=cleanup_expired_emails, daemon=True)
cleanup_thread.start()

print("\n🚀 API de Email Descartável iniciada!")
print("📧 Interface web: http://localhost:5000")
print("🔧 Debug: http://localhost:5000/api/debug")
print("📋 Emails ativos: http://localhost:5000/api/emails\n")

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)