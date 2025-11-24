# app.py - Sistema de Gestão de Medicamentos COM CHAT
from flask import Flask, request, jsonify, render_template, redirect
from flask_cors import CORS
from datetime import datetime, timedelta
import os

app = Flask(__name__)
CORS(app, resources={r"/api/*": {"origins": "*", "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"], "allow_headers": ["Content-Type", "Authorization"]}})

app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://adminplanck:Planck171826@localhost:5432/gestao_medicamentos'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'chave-secreta-123'

from models import db
db.init_app(app)

from models import (UnidadeSanitaria, Categoria, Produto, Stock, 
                   Movimentacao, Alerta, Usuario, Fornecedor, MensagemChat)

# ============== PÁGINAS ==============
@app.route('/')
def index():
    return redirect('/login')

@app.route('/login')
def login_page():
    return render_template('login.html')

@app.route('/dashboard')
def dashboard_page():
    return render_template('dashboard.html')

# ============== API AUTENTICAÇÃO ==============
@app.route('/api/auth/login', methods=['POST', 'OPTIONS'])
def api_login():
    if request.method == 'OPTIONS':
        response = jsonify({'status': 'ok'})
        response.headers.add('Access-Control-Allow-Origin', '*')
        response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
        response.headers.add('Access-Control-Allow-Methods', 'POST')
        return response
    
    from werkzeug.security import check_password_hash
    import jwt
    
    try:
        dados = request.get_json()
        
        if not dados:
            return jsonify({'erro': 'Dados não fornecidos'}), 400
        
        email = dados.get('email', '').strip()
        senha = dados.get('senha', '').strip()
        
        if not email or not senha:
            return jsonify({'erro': 'Email e senha obrigatórios'}), 400
        
        usuario = Usuario.query.filter_by(email=email).first()
        
        if not usuario:
            return jsonify({'erro': 'Email ou senha incorretos'}), 401
        
        if not check_password_hash(usuario.senha_hash, senha):
            return jsonify({'erro': 'Email ou senha incorretos'}), 401
        
        if not usuario.ativo:
            return jsonify({'erro': 'Usuário desativado'}), 401
        
        token = jwt.encode({
            'usuario_id': usuario.id,
            'email': usuario.email,
            'exp': datetime.utcnow() + timedelta(hours=24)
        }, app.config['SECRET_KEY'], algorithm='HS256')
        
        return jsonify({
            'mensagem': 'Login bem-sucedido',
            'token': token,
            'usuario': {
                'id': usuario.id,
                'nome': usuario.nome,
                'email': usuario.email,
                'nivel_acesso': usuario.nivel_acesso
            }
        })
    
    except Exception as e:
        return jsonify({'erro': f'Erro: {str(e)}'}), 500

@app.route('/api/auth/usuarios', methods=['GET'])
def api_usuarios():
    usuarios = Usuario.query.all()
    return jsonify([{
        'id': u.id, 'nome': u.nome, 'email': u.email,
        'cargo': u.cargo, 'nivel_acesso': u.nivel_acesso, 'ativo': u.ativo
    } for u in usuarios])

# ============== API HEALTH ==============
@app.route('/api/health')
def health():
    return jsonify({'status': 'online', 'timestamp': datetime.utcnow().isoformat()})

# ============== API DASHBOARD ==============
@app.route('/api/dashboard/resumo')
def dashboard_resumo():
    total_unidades = UnidadeSanitaria.query.filter_by(ativo=True).count()
    total_produtos = Produto.query.filter_by(ativo=True).count()
    alertas_pendentes = Alerta.query.filter_by(resolvido=False).count()
    alertas_criticos = Alerta.query.filter_by(resolvido=False, nivel='CRITICO').count()
    
    return jsonify({
        'total_unidades': total_unidades,
        'total_produtos': total_produtos,
        'alertas_pendentes': alertas_pendentes,
        'alertas_criticos': alertas_criticos
    })

# ============== API UNIDADES ==============
@app.route('/api/unidades', methods=['GET'])
def listar_unidades():
    unidades = UnidadeSanitaria.query.filter_by(ativo=True).all()
    return jsonify([{
        'id': u.id, 'nome': u.nome, 'tipo': u.tipo,
        'provincia': u.provincia, 'distrito': u.distrito
    } for u in unidades])

# ============== API PRODUTOS ==============
@app.route('/api/produtos', methods=['GET'])
def listar_produtos():
    produtos = Produto.query.filter_by(ativo=True).all()
    return jsonify([{
        'id': p.id, 'codigo': p.codigo, 'nome': p.nome,
        'tipo': p.tipo, 'stock_minimo': p.stock_minimo
    } for p in produtos])

# ============== API STOCK ==============
@app.route('/api/stock', methods=['GET'])
def listar_stock():
    status_filtro = request.args.get('status')
    
    stocks = db.session.query(Stock, Produto, UnidadeSanitaria).join(
        Produto, Produto.id == Stock.produto_id
    ).join(UnidadeSanitaria, UnidadeSanitaria.id == Stock.unidade_id).all()
    
    resultado = []
    for s in stocks:
        if s.Stock.quantidade <= s.Produto.stock_critico:
            status = 'CRITICO'
        elif s.Stock.quantidade <= s.Produto.stock_minimo:
            status = 'BAIXO'
        else:
            status = 'NORMAL'
        
        if status_filtro and status != status_filtro:
            continue
            
        resultado.append({
            'id': s.Stock.id,
            'codigo': s.Produto.codigo,
            'produto': s.Produto.nome,
            'unidade': s.UnidadeSanitaria.nome,
            'quantidade': s.Stock.quantidade,
            'stock_minimo': s.Produto.stock_minimo,
            'status': status
        })
    
    return jsonify(resultado)

# ============== API MOVIMENTAÇÕES ==============
@app.route('/api/movimentacoes', methods=['GET'])
def listar_movimentacoes():
    limit = int(request.args.get('limit', 50))
    
    movs = db.session.query(Movimentacao, Produto, UnidadeSanitaria).join(
        Produto, Produto.id == Movimentacao.produto_id
    ).join(UnidadeSanitaria, UnidadeSanitaria.id == Movimentacao.unidade_id
    ).order_by(Movimentacao.criado_em.desc()).limit(limit).all()
    
    return jsonify([{
        'id': m.Movimentacao.id,
        'tipo': m.Movimentacao.tipo,
        'produto': m.Produto.nome,
        'unidade': m.UnidadeSanitaria.nome,
        'quantidade': m.Movimentacao.quantidade,
        'motivo': m.Movimentacao.motivo,
        'data': m.Movimentacao.criado_em.isoformat()
    } for m in movs])

@app.route('/api/movimentacoes', methods=['POST'])
def criar_movimentacao():
    dados = request.get_json()
    
    mov = Movimentacao(
        unidade_id=dados['unidade_id'],
        produto_id=dados['produto_id'],
        tipo=dados['tipo'],
        quantidade=dados['quantidade'],
        motivo=dados.get('motivo')
    )
    db.session.add(mov)
    
    stock = Stock.query.filter_by(
        unidade_id=dados['unidade_id'],
        produto_id=dados['produto_id']
    ).first()
    
    if not stock:
        stock = Stock(
            unidade_id=dados['unidade_id'],
            produto_id=dados['produto_id'],
            quantidade=0
        )
        db.session.add(stock)
    
    if dados['tipo'] == 'ENTRADA':
        stock.quantidade += dados['quantidade']
    elif dados['tipo'] == 'SAIDA':
        if stock.quantidade < dados['quantidade']:
            return jsonify({'erro': 'Stock insuficiente'}), 400
        stock.quantidade -= dados['quantidade']
    
    db.session.commit()
    
    produto = Produto.query.get(dados['produto_id'])
    if stock.quantidade <= produto.stock_critico:
        alerta_existe = Alerta.query.filter_by(
            unidade_id=dados['unidade_id'],
            produto_id=dados['produto_id'],
            resolvido=False
        ).first()
        
        if not alerta_existe:
            alerta = Alerta(
                unidade_id=dados['unidade_id'],
                produto_id=dados['produto_id'],
                tipo='STOCK_CRITICO',
                nivel='CRITICO',
                mensagem=f'{produto.nome} com apenas {stock.quantidade} unidades!'
            )
            db.session.add(alerta)
            db.session.commit()
    
    return jsonify({'mensagem': 'Movimentação registrada', 'id': mov.id}), 201

# ============== API ALERTAS ==============
@app.route('/api/alertas', methods=['GET'])
def listar_alertas():
    alertas = db.session.query(Alerta, UnidadeSanitaria, Produto).join(
        UnidadeSanitaria, UnidadeSanitaria.id == Alerta.unidade_id
    ).join(Produto, Produto.id == Alerta.produto_id
    ).filter(Alerta.resolvido == False
    ).order_by(Alerta.criado_em.desc()).all()
    
    return jsonify([{
        'id': a.Alerta.id,
        'tipo': a.Alerta.tipo,
        'nivel': a.Alerta.nivel,
        'mensagem': a.Alerta.mensagem,
        'unidade': a.UnidadeSanitaria.nome,
        'produto': a.Produto.nome,
        'data': a.Alerta.criado_em.isoformat()
    } for a in alertas])

@app.route('/api/alertas/<int:id>/resolver', methods=['PUT'])
def resolver_alerta(id):
    alerta = Alerta.query.get_or_404(id)
    alerta.resolvido = True
    db.session.commit()
    return jsonify({'mensagem': 'Alerta resolvido'})

# ============== API CHAT ==============
@app.route('/api/chat/mensagens', methods=['GET'])
def listar_mensagens_chat():
    limit = int(request.args.get('limit', 100))
    ultima_id = request.args.get('ultima_id', 0)
    
    query = MensagemChat.query
    if ultima_id:
        query = query.filter(MensagemChat.id > ultima_id)
    
    mensagens = query.order_by(MensagemChat.criado_em.desc()).limit(limit).all()
    return jsonify([m.to_dict() for m in reversed(mensagens)])

@app.route('/api/chat/mensagens', methods=['POST'])
def enviar_mensagem_chat():
    dados = request.get_json()
    
    if not dados or not dados.get('mensagem'):
        return jsonify({'erro': 'Mensagem vazia'}), 400
    
    usuario_id = dados.get('usuario_id', 1)
    
    nova_mensagem = MensagemChat(
        usuario_id=usuario_id,
        mensagem=dados['mensagem']
    )
    
    db.session.add(nova_mensagem)
    db.session.commit()
    
    return jsonify({'mensagem': 'Enviada', 'dados': nova_mensagem.to_dict()}), 201

@app.route('/api/chat/mensagens/novas', methods=['GET'])
def verificar_novas_mensagens_chat():
    ultima_id = int(request.args.get('ultima_id', 0))
    count = MensagemChat.query.filter(MensagemChat.id > ultima_id).count()
    return jsonify({'novas_mensagens': count})

# ============== RELATÓRIOS PDF ==============
@app.route('/api/relatorios/pdf/stock-provincia')
def relatorio_stock():
    from reportlab.lib.pagesizes import A4
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib import colors
    from io import BytesIO
    from flask import send_file
    
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    elements = []
    styles = getSampleStyleSheet()
    
    elements.append(Paragraph("RELATÓRIO DE STOCK", styles['Title']))
    elements.append(Spacer(1, 20))
    
    dados = [['Província', 'Unidade', 'Produto', 'Qtd']]
    
    stocks = db.session.query(Stock, Produto, UnidadeSanitaria).join(
        Produto).join(UnidadeSanitaria).limit(50).all()
    
    for s in stocks:
        dados.append([
            s.UnidadeSanitaria.provincia[:15],
            s.UnidadeSanitaria.nome[:20],
            s.Produto.nome[:20],
            str(s.Stock.quantidade)
        ])
    
    table = Table(dados)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.blue),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ]))
    elements.append(table)
    
    doc.build(elements)
    buffer.seek(0)
    
    return send_file(buffer, mimetype='application/pdf', download_name='stock.pdf')

@app.route('/api/relatorios/pdf/produtos-criticos')
def relatorio_criticos():
    from reportlab.lib.pagesizes import A4
    from reportlab.platypus import SimpleDocTemplate, Paragraph
    from reportlab.lib.styles import getSampleStyleSheet
    from io import BytesIO
    from flask import send_file
    
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    elements = []
    styles = getSampleStyleSheet()
    
    elements.append(Paragraph("PRODUTOS CRÍTICOS", styles['Title']))
    
    doc.build(elements)
    buffer.seek(0)
    
    return send_file(buffer, mimetype='application/pdf', download_name='criticos.pdf')

@app.route('/api/relatorios/pdf/movimentacoes')
def relatorio_movimentacoes():
    return relatorio_stock()

@app.route('/api/relatorios/pdf/validades')
def relatorio_validades():
    return relatorio_stock()

# ============== INICIAR ==============
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    
    print("\n" + "="*60)
    print("🏥 SISTEMA DE GESTÃO DE MEDICAMENTOS - MISAU")
    print("="*60)
    print("✅ Servidor iniciado!")
    print("🌐 Acesse: http://127.0.0.1:5000")
    print("🔑 Login: admin@misau.gov.mz / Admin@123")
    print("💬 Chat integrado!")
    print("="*60 + "\n")
    
    app.run(debug=True, host='127.0.0.1', port=5000, threaded=True)