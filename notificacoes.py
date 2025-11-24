# notificacoes.py - Sistema de Notificações por Email
from flask import Blueprint, request, jsonify, render_template_string
from flask_mail import Mail, Message
from apscheduler.schedulers.background import BackgroundScheduler
from datetime import datetime, timedelta
import os

notificacoes_bp = Blueprint('notificacoes', __name__)
mail = Mail()

TEMPLATE_ALERTA = """
<!DOCTYPE html>
<html>
<head>
    <style>
        body { font-family: Arial, sans-serif; line-height: 1.6; color: #333; }
        .container { max-width: 600px; margin: 0 auto; padding: 20px; }
        .header { background: #1e40af; color: white; padding: 20px; text-align: center; }
        .content { padding: 20px; background: #f9fafb; }
        .alert-box { padding: 15px; margin: 10px 0; border-radius: 8px; }
        .critico { background: #fee2e2; border-left: 4px solid #dc2626; }
        .aviso { background: #fef3c7; border-left: 4px solid #f59e0b; }
        .footer { padding: 15px; text-align: center; font-size: 12px; color: #666; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>Sistema de Gestão de Medicamentos</h1>
            <p>MISAU - Moçambique</p>
        </div>
        <div class="content">
            <h2>Alerta: {{ tipo_alerta }}</h2>
            <p>Prezado(a) <strong>{{ destinatario }}</strong>,</p>
            <p>Foi detectada uma situação que requer a sua atenção:</p>
            <div class="alert-box {{ nivel }}">
                <strong>{{ titulo }}</strong><br>
                {{ mensagem }}
            </div>
            <p><strong>Detalhes:</strong></p>
            <ul>
                <li><strong>Unidade:</strong> {{ unidade }}</li>
                <li><strong>Produto:</strong> {{ produto }}</li>
                <li><strong>Data/Hora:</strong> {{ data_hora }}</li>
            </ul>
            <p>Por favor, tome as medidas necessárias o mais breve possível.</p>
        </div>
        <div class="footer">
            <p>Este é um email automático do Sistema de Gestão de Medicamentos.</p>
        </div>
    </div>
</body>
</html>
"""

TEMPLATE_RELATORIO_DIARIO = """
<!DOCTYPE html>
<html>
<head>
    <style>
        body { font-family: Arial, sans-serif; line-height: 1.6; color: #333; }
        .container { max-width: 700px; margin: 0 auto; padding: 20px; }
        .header { background: #1e40af; color: white; padding: 20px; text-align: center; }
        .content { padding: 20px; background: #f9fafb; }
        .stat-box { display: inline-block; width: 45%; padding: 15px; margin: 5px; 
                   background: white; border-radius: 8px; text-align: center; }
        .stat-number { font-size: 28px; font-weight: bold; color: #1e40af; }
        table { width: 100%; border-collapse: collapse; margin: 15px 0; }
        th, td { padding: 10px; border: 1px solid #ddd; text-align: left; }
        th { background: #1e40af; color: white; }
        .footer { padding: 15px; text-align: center; font-size: 12px; color: #666; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>Relatório Diário</h1>
            <p>{{ data_relatorio }}</p>
        </div>
        <div class="content">
            <h2>Resumo do Dia</h2>
            <div style="text-align: center;">
                <div class="stat-box">
                    <div class="stat-number">{{ total_alertas }}</div>
                    <div>Alertas Pendentes</div>
                </div>
                <div class="stat-box">
                    <div class="stat-number" style="color: #dc2626;">{{ alertas_criticos }}</div>
                    <div>Alertas Críticos</div>
                </div>
            </div>
            <div style="text-align: center; margin-top: 10px;">
                <div class="stat-box">
                    <div class="stat-number" style="color: #16a34a;">{{ entradas }}</div>
                    <div>Entradas Hoje</div>
                </div>
                <div class="stat-box">
                    <div class="stat-number" style="color: #f59e0b;">{{ saidas }}</div>
                    <div>Saídas Hoje</div>
                </div>
            </div>
        </div>
        <div class="footer">
            <p>Sistema de Gestão de Medicamentos - MISAU</p>
        </div>
    </div>
</body>
</html>
"""

def enviar_email(destinatarios, assunto, html_content):
    try:
        msg = Message(
            subject=assunto,
            recipients=destinatarios if isinstance(destinatarios, list) else [destinatarios],
            html=html_content
        )
        mail.send(msg)
        print(f"Email enviado para: {destinatarios}")
        return True
    except Exception as e:
        print(f"Erro ao enviar email: {str(e)}")
        return False

def enviar_alerta_email(alerta, destinatarios):
    from models import UnidadeSanitaria, Produto
    
    unidade = UnidadeSanitaria.query.get(alerta.unidade_id)
    produto = Produto.query.get(alerta.produto_id)
    
    html = render_template_string(
        TEMPLATE_ALERTA,
        tipo_alerta=alerta.tipo,
        destinatario="Gestor",
        nivel=alerta.nivel.lower(),
        titulo=f"Alerta {alerta.nivel}",
        mensagem=alerta.mensagem,
        unidade=unidade.nome if unidade else "N/A",
        produto=produto.nome if produto else "N/A",
        data_hora=datetime.now().strftime("%d/%m/%Y %H:%M"),
        link_sistema=os.environ.get('APP_URL', 'http://localhost:5000')
    )
    
    return enviar_email(
        destinatarios,
        f"[{alerta.nivel}] Alerta - Sistema de Gestão de Medicamentos",
        html
    )

def enviar_relatorio_diario(destinatarios):
    from models import db, Alerta, Movimentacao
    
    hoje = datetime.utcnow().date()
    
    total_alertas = Alerta.query.filter_by(resolvido=False).count()
    alertas_criticos = Alerta.query.filter_by(resolvido=False, nivel='CRITICO').count()
    
    entradas = Movimentacao.query.filter(
        Movimentacao.tipo == 'ENTRADA',
        db.func.date(Movimentacao.criado_em) == hoje
    ).count()
    
    saidas = Movimentacao.query.filter(
        Movimentacao.tipo == 'SAIDA',
        db.func.date(Movimentacao.criado_em) == hoje
    ).count()
    
    html = render_template_string(
        TEMPLATE_RELATORIO_DIARIO,
        data_relatorio=hoje.strftime('%d/%m/%Y'),
        total_alertas=total_alertas,
        alertas_criticos=alertas_criticos,
        entradas=entradas,
        saidas=saidas
    )
    
    return enviar_email(
        destinatarios,
        f"Relatório Diário - {hoje.strftime('%d/%m/%Y')} - Gestão de Medicamentos",
        html
    )

def verificar_e_enviar_alertas():
    from models import db, Alerta, Stock, Produto, Usuario
    from app import app
    
    with app.app_context():
        print(f"[{datetime.now()}] Verificando alertas...")
        
        stocks = db.session.query(Stock, Produto).join(Produto).filter(
            Stock.quantidade <= Produto.stock_critico
        ).all()
        
        for s in stocks:
            alerta_existente = Alerta.query.filter_by(
                unidade_id=s.Stock.unidade_id,
                produto_id=s.Stock.produto_id,
                resolvido=False
            ).first()
            
            if not alerta_existente:
                novo_alerta = Alerta(
                    unidade_id=s.Stock.unidade_id,
                    produto_id=s.Stock.produto_id,
                    tipo='STOCK_CRITICO' if s.Stock.quantidade == 0 else 'STOCK_BAIXO',
                    nivel='CRITICO' if s.Stock.quantidade <= s.Produto.stock_critico else 'AVISO',
                    mensagem=f'{s.Produto.nome} com apenas {s.Stock.quantidade} unidades!'
                )
                db.session.add(novo_alerta)
                db.session.commit()
                
                gestores = Usuario.query.filter(
                    Usuario.nivel_acesso.in_(['ADMIN', 'MISAU', 'DPS']),
                    Usuario.ativo == True
                ).all()
                
                emails = [g.email for g in gestores]
                if emails:
                    enviar_alerta_email(novo_alerta, emails)
        
        print(f"[{datetime.now()}] Verificação de alertas concluída")

def iniciar_agendador(app):
    scheduler = BackgroundScheduler()
    
    scheduler.add_job(
        func=verificar_e_enviar_alertas,
        trigger='interval',
        minutes=30,
        id='verificar_alertas'
    )
    
    scheduler.start()
    print("Agendador de tarefas iniciado!")
    
    return scheduler

@notificacoes_bp.route('/api/notificacoes/testar-email', methods=['POST'])
def testar_email():
    dados = request.json
    email = dados.get('email')
    
    if not email:
        return jsonify({'erro': 'Email não fornecido'}), 400
    
    sucesso = enviar_email(
        email,
        "Teste - Sistema de Gestão de Medicamentos",
        "<h1>Teste de Email</h1><p>Se você recebeu este email, as notificações estão funcionando!</p>"
    )
    
    if sucesso:
        return jsonify({'mensagem': 'Email de teste enviado com sucesso'})
    return jsonify({'erro': 'Falha ao enviar email'}), 500