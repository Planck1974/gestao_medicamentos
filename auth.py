# auth.py - Sistema de Autenticação
from flask import Blueprint, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import jwt
import datetime
import os

auth_bp = Blueprint('auth', __name__)
SECRET_KEY = os.environ.get('SECRET_KEY', 'chave-secreta-123')

# ============== ROTA DE LOGIN ==============
@auth_bp.route('/api/auth/login', methods=['POST'])
def login():
    """Autenticar usuário e retornar token JWT"""
    from models import Usuario
    
    dados = request.json
    
    if not dados:
        return jsonify({'erro': 'Dados não fornecidos'}), 400
    
    email = dados.get('email')
    senha = dados.get('senha')
    
    if not email or not senha:
        return jsonify({'erro': 'Email e senha são obrigatórios'}), 400
    
    # Buscar usuário
    usuario = Usuario.query.filter_by(email=email).first()
    
    if not usuario:
        return jsonify({'erro': 'Email ou senha incorretos'}), 401
    
    # Verificar senha
    if not check_password_hash(usuario.senha_hash, senha):
        return jsonify({'erro': 'Email ou senha incorretos'}), 401
    
    # Verificar se está ativo
    if not usuario.ativo:
        return jsonify({'erro': 'Usuário desativado'}), 401
    
    # Gerar token JWT (válido por 24 horas)
    token = jwt.encode({
        'usuario_id': usuario.id,
        'email': usuario.email,
        'nivel_acesso': usuario.nivel_acesso,
        'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=24)
    }, SECRET_KEY, algorithm='HS256')
    
    return jsonify({
        'mensagem': 'Login bem-sucedido',
        'token': token,
        'usuario': {
            'id': usuario.id,
            'nome': usuario.nome,
            'email': usuario.email,
            'nivel_acesso': usuario.nivel_acesso,
            'unidade_id': usuario.unidade_id
        }
    })

# ============== ROTA DE LOGOUT ==============
@auth_bp.route('/api/auth/logout', methods=['POST'])
def logout():
    return jsonify({'mensagem': 'Logout realizado com sucesso'})

# ============== ROTA DE PERFIL ==============
@auth_bp.route('/api/auth/perfil', methods=['GET'])
def obter_perfil():
    from models import Usuario
    
    token = request.headers.get('Authorization')
    if not token:
        return jsonify({'erro': 'Token não fornecido'}), 401
    
    try:
        token = token.replace('Bearer ', '')
        dados = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        usuario = Usuario.query.get(dados['usuario_id'])
        
        if not usuario:
            return jsonify({'erro': 'Usuário não encontrado'}), 404
        
        return jsonify({
            'id': usuario.id,
            'nome': usuario.nome,
            'email': usuario.email,
            'cargo': usuario.cargo,
            'nivel_acesso': usuario.nivel_acesso
        })
    except jwt.ExpiredSignatureError:
        return jsonify({'erro': 'Token expirado'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'erro': 'Token inválido'}), 401

# ============== ROTA DE VERIFICAR TOKEN ==============
@auth_bp.route('/api/auth/verificar', methods=['GET'])
def verificar_token():
    token = request.headers.get('Authorization')
    if not token:
        return jsonify({'valido': False}), 401
    
    try:
        token = token.replace('Bearer ', '')
        jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        return jsonify({'valido': True})
    except:
        return jsonify({'valido': False}), 401

# ============== ROTA PARA LISTAR USUÁRIOS ==============
@auth_bp.route('/api/auth/usuarios', methods=['GET'])
def listar_usuarios():
    from models import Usuario
    
    usuarios = Usuario.query.all()
    return jsonify([{
        'id': u.id,
        'nome': u.nome,
        'email': u.email,
        'cargo': u.cargo,
        'nivel_acesso': u.nivel_acesso,
        'ativo': u.ativo
    } for u in usuarios])

# ============== ROTA PARA CRIAR USUÁRIO ==============
@auth_bp.route('/api/auth/registrar', methods=['POST'])
def registrar_usuario():
    from models import db, Usuario
    
    dados = request.json
    
    # Verificar se email já existe
    if Usuario.query.filter_by(email=dados['email']).first():
        return jsonify({'erro': 'Email já cadastrado'}), 400
    
    novo_usuario = Usuario(
        nome=dados['nome'],
        email=dados['email'],
        senha_hash=generate_password_hash(dados['senha']),
        cargo=dados.get('cargo'),
        nivel_acesso=dados.get('nivel_acesso', 'UNIDADE'),
        unidade_id=dados.get('unidade_id')
    )
    
    db.session.add(novo_usuario)
    db.session.commit()
    
    return jsonify({
        'mensagem': 'Usuário criado com sucesso',
        'usuario_id': novo_usuario.id
    }), 201

# ============== ROTA PARA ALTERAR SENHA ==============
@auth_bp.route('/api/auth/alterar-senha', methods=['PUT'])
def alterar_senha():
    from models import db, Usuario
    
    token = request.headers.get('Authorization')
    if not token:
        return jsonify({'erro': 'Token não fornecido'}), 401
    
    try:
        token = token.replace('Bearer ', '')
        dados_token = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        usuario = Usuario.query.get(dados_token['usuario_id'])
        
        dados = request.json
        
        if not check_password_hash(usuario.senha_hash, dados['senha_atual']):
            return jsonify({'erro': 'Senha atual incorreta'}), 400
        
        usuario.senha_hash = generate_password_hash(dados['nova_senha'])
        db.session.commit()
        
        return jsonify({'mensagem': 'Senha alterada com sucesso'})
    except:
        return jsonify({'erro': 'Erro ao alterar senha'}), 400