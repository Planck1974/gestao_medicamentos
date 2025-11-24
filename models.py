# models.py - Estrutura do Banco de Dados COM CHAT
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

# ============== UNIDADE SANITÁRIA ==============
class UnidadeSanitaria(db.Model):
    __tablename__ = 'unidades_sanitarias'
    
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(200), nullable=False)
    tipo = db.Column(db.String(50))
    provincia = db.Column(db.String(100), nullable=False)
    distrito = db.Column(db.String(100), nullable=False)
    endereco = db.Column(db.String(300))
    telefone = db.Column(db.String(20))
    email = db.Column(db.String(100))
    responsavel = db.Column(db.String(150))
    ativo = db.Column(db.Boolean, default=True)
    criado_em = db.Column(db.DateTime, default=datetime.utcnow)
    
    stock = db.relationship('Stock', backref='unidade', lazy=True)
    movimentacoes = db.relationship('Movimentacao', backref='unidade', lazy=True)

# ============== CATEGORIA ==============
class Categoria(db.Model):
    __tablename__ = 'categorias'
    
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    tipo = db.Column(db.String(50))
    descricao = db.Column(db.Text)
    
    produtos = db.relationship('Produto', backref='categoria', lazy=True)

# ============== PRODUTO ==============
class Produto(db.Model):
    __tablename__ = 'produtos'
    
    id = db.Column(db.Integer, primary_key=True)
    codigo = db.Column(db.String(50), unique=True, nullable=False)
    nome = db.Column(db.String(200), nullable=False)
    descricao = db.Column(db.Text)
    tipo = db.Column(db.String(50), nullable=False)
    categoria_id = db.Column(db.Integer, db.ForeignKey('categorias.id'))
    unidade_medida = db.Column(db.String(30))
    stock_minimo = db.Column(db.Integer, default=10)
    stock_critico = db.Column(db.Integer, default=5)
    preco_unitario = db.Column(db.Numeric(10, 2))
    requer_receita = db.Column(db.Boolean, default=False)
    ativo = db.Column(db.Boolean, default=True)
    criado_em = db.Column(db.DateTime, default=datetime.utcnow)
    
    stock = db.relationship('Stock', backref='produto', lazy=True)
    movimentacoes = db.relationship('Movimentacao', backref='produto', lazy=True)

# ============== STOCK ==============
class Stock(db.Model):
    __tablename__ = 'stock'
    
    id = db.Column(db.Integer, primary_key=True)
    unidade_id = db.Column(db.Integer, db.ForeignKey('unidades_sanitarias.id'), nullable=False)
    produto_id = db.Column(db.Integer, db.ForeignKey('produtos.id'), nullable=False)
    quantidade = db.Column(db.Integer, default=0)
    lote = db.Column(db.String(50))
    data_validade = db.Column(db.Date)
    localizacao = db.Column(db.String(100))
    atualizado_em = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    __table_args__ = (
        db.UniqueConstraint('unidade_id', 'produto_id', 'lote', name='unique_stock'),
    )

# ============== MOVIMENTAÇÃO ==============
class Movimentacao(db.Model):
    __tablename__ = 'movimentacoes'
    
    id = db.Column(db.Integer, primary_key=True)
    unidade_id = db.Column(db.Integer, db.ForeignKey('unidades_sanitarias.id'), nullable=False)
    produto_id = db.Column(db.Integer, db.ForeignKey('produtos.id'), nullable=False)
    tipo = db.Column(db.String(20), nullable=False)
    quantidade = db.Column(db.Integer, nullable=False)
    motivo = db.Column(db.String(200))
    documento_ref = db.Column(db.String(100))
    lote = db.Column(db.String(50))
    origem_destino = db.Column(db.String(200))
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'))
    observacoes = db.Column(db.Text)
    criado_em = db.Column(db.DateTime, default=datetime.utcnow)

# ============== ALERTA ==============
class Alerta(db.Model):
    __tablename__ = 'alertas'
    
    id = db.Column(db.Integer, primary_key=True)
    unidade_id = db.Column(db.Integer, db.ForeignKey('unidades_sanitarias.id'), nullable=False)
    produto_id = db.Column(db.Integer, db.ForeignKey('produtos.id'), nullable=False)
    tipo = db.Column(db.String(50), nullable=False)
    mensagem = db.Column(db.Text, nullable=False)
    nivel = db.Column(db.String(20))
    lido = db.Column(db.Boolean, default=False)
    resolvido = db.Column(db.Boolean, default=False)
    criado_em = db.Column(db.DateTime, default=datetime.utcnow)
    
    unidade = db.relationship('UnidadeSanitaria', backref='alertas')
    produto = db.relationship('Produto', backref='alertas')

# ============== USUÁRIO ==============
class Usuario(db.Model):
    __tablename__ = 'usuarios'
    
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    senha_hash = db.Column(db.String(256), nullable=False)
    cargo = db.Column(db.String(100))
    nivel_acesso = db.Column(db.String(20))
    unidade_id = db.Column(db.Integer, db.ForeignKey('unidades_sanitarias.id'))
    ativo = db.Column(db.Boolean, default=True)
    criado_em = db.Column(db.DateTime, default=datetime.utcnow)
    
    unidade = db.relationship('UnidadeSanitaria', backref='usuarios')
    movimentacoes = db.relationship('Movimentacao', backref='usuario', lazy=True)
    mensagens = db.relationship('MensagemChat', backref='usuario', lazy=True)

# ============== FORNECEDOR ==============
class Fornecedor(db.Model):
    __tablename__ = 'fornecedores'
    
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(200), nullable=False)
    nuit = db.Column(db.String(20))
    endereco = db.Column(db.String(300))
    telefone = db.Column(db.String(20))
    email = db.Column(db.String(100))
    pessoa_contacto = db.Column(db.String(150))
    ativo = db.Column(db.Boolean, default=True)
    criado_em = db.Column(db.DateTime, default=datetime.utcnow)

# ============== MENSAGENS DO CHAT ==============
class MensagemChat(db.Model):
    __tablename__ = 'mensagens_chat'
    
    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    mensagem = db.Column(db.Text, nullable=False)
    arquivo_url = db.Column(db.String(500))
    lida = db.Column(db.Boolean, default=False)
    criado_em = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'usuario_id': self.usuario_id,
            'usuario_nome': self.usuario.nome,
            'usuario_email': self.usuario.email,
            'usuario_nivel': self.usuario.nivel_acesso,
            'mensagem': self.mensagem,
            'arquivo_url': self.arquivo_url,
            'lida': self.lida,
            'data': self.criado_em.isoformat()
        }