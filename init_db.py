# init_db.py - Script de Inicialização do Banco de Dados
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash
import random

def criar_tabelas(app, db):
    print("Criando tabelas...")
    with app.app_context():
        db.create_all()
    print("Tabelas criadas com sucesso!")

def criar_usuarios_iniciais(app, db):
    from models import Usuario
    print("Criando usuários iniciais...")
    
    usuarios = [
        {'nome': 'Administrador MISAU', 'email': 'admin@misau.gov.mz', 'senha': 'Admin@123', 'cargo': 'Administrador do Sistema', 'nivel_acesso': 'ADMIN'},
        {'nome': 'Gestor MISAU', 'email': 'gestor@misau.gov.mz', 'senha': 'Misau@123', 'cargo': 'Gestor Nacional', 'nivel_acesso': 'MISAU'},
        {'nome': 'Director DPS Maputo', 'email': 'dps.maputo@misau.gov.mz', 'senha': 'Dps@123', 'cargo': 'Director Provincial', 'nivel_acesso': 'DPS'}
    ]
    
    with app.app_context():
        for u in usuarios:
            if not Usuario.query.filter_by(email=u['email']).first():
                usuario = Usuario(
                    nome=u['nome'], email=u['email'],
                    senha_hash=generate_password_hash(u['senha']),
                    cargo=u['cargo'], nivel_acesso=u['nivel_acesso']
                )
                db.session.add(usuario)
        db.session.commit()
    print("Usuários criados!")

def criar_categorias(app, db):
    from models import Categoria
    print("Criando categorias...")
    
    categorias = [
        {'nome': 'Analgésicos', 'tipo': 'Medicamento'},
        {'nome': 'Antibióticos', 'tipo': 'Medicamento'},
        {'nome': 'Antimaláricos', 'tipo': 'Medicamento'},
        {'nome': 'Antiretrovirais', 'tipo': 'Medicamento'},
        {'nome': 'Vacinas', 'tipo': 'Medicamento'},
        {'nome': 'Soros', 'tipo': 'Medicamento'},
        {'nome': 'Equipamentos', 'tipo': 'Equipamento'},
        {'nome': 'Material Consumo', 'tipo': 'Equipamento'}
    ]
    
    with app.app_context():
        for c in categorias:
            if not Categoria.query.filter_by(nome=c['nome']).first():
                db.session.add(Categoria(**c))
        db.session.commit()
    print("Categorias criadas!")

def criar_unidades_sanitarias(app, db):
    from models import UnidadeSanitaria
    print("Criando unidades sanitárias...")
    
    unidades = [
        {'nome': 'Hospital Central de Maputo', 'tipo': 'Hospital Central', 'provincia': 'Maputo Cidade', 'distrito': 'KaMpfumo'},
        {'nome': 'Hospital José Macamo', 'tipo': 'Hospital Geral', 'provincia': 'Maputo Cidade', 'distrito': 'KaMavota'},
        {'nome': 'Centro de Saúde Alto Maé', 'tipo': 'Centro de Saúde', 'provincia': 'Maputo Cidade', 'distrito': 'KaMpfumo'},
        {'nome': 'Hospital Provincial Matola', 'tipo': 'Hospital Provincial', 'provincia': 'Maputo Província', 'distrito': 'Matola'},
        {'nome': 'Centro de Saúde Machava', 'tipo': 'Centro de Saúde', 'provincia': 'Maputo Província', 'distrito': 'Matola'},
        {'nome': 'Hospital Provincial Gaza', 'tipo': 'Hospital Provincial', 'provincia': 'Gaza', 'distrito': 'Xai-Xai'},
        {'nome': 'Hospital Central Beira', 'tipo': 'Hospital Central', 'provincia': 'Sofala', 'distrito': 'Beira'},
        {'nome': 'Hospital Central Nampula', 'tipo': 'Hospital Central', 'provincia': 'Nampula', 'distrito': 'Nampula'}
    ]
    
    with app.app_context():
        for u in unidades:
            if not UnidadeSanitaria.query.filter_by(nome=u['nome']).first():
                db.session.add(UnidadeSanitaria(**u))
        db.session.commit()
    print("Unidades sanitárias criadas!")

def criar_produtos(app, db):
    from models import Produto
    print("Criando produtos...")
    
    produtos = [
        {'codigo': 'MED001', 'nome': 'Paracetamol 500mg', 'tipo': 'Medicamento', 'unidade_medida': 'Comprimidos', 'stock_minimo': 100, 'stock_critico': 30},
        {'codigo': 'MED002', 'nome': 'Ibuprofeno 400mg', 'tipo': 'Medicamento', 'unidade_medida': 'Comprimidos', 'stock_minimo': 80, 'stock_critico': 25},
        {'codigo': 'MED003', 'nome': 'Amoxicilina 250mg', 'tipo': 'Medicamento', 'unidade_medida': 'Cápsulas', 'stock_minimo': 150, 'stock_critico': 50},
        {'codigo': 'MED004', 'nome': 'Azitromicina 500mg', 'tipo': 'Medicamento', 'unidade_medida': 'Comprimidos', 'stock_minimo': 100, 'stock_critico': 30},
        {'codigo': 'MED005', 'nome': 'Artemether-Lumefantrina', 'tipo': 'Medicamento', 'unidade_medida': 'Comprimidos', 'stock_minimo': 200, 'stock_critico': 60},
        {'codigo': 'MED006', 'nome': 'TDF/3TC/DTG (TLD)', 'tipo': 'Medicamento', 'unidade_medida': 'Comprimidos', 'stock_minimo': 500, 'stock_critico': 150},
        {'codigo': 'MED007', 'nome': 'Soro Fisiológico 500ml', 'tipo': 'Medicamento', 'unidade_medida': 'Frascos', 'stock_minimo': 200, 'stock_critico': 50},
        {'codigo': 'MED008', 'nome': 'Soro Glicosado 500ml', 'tipo': 'Medicamento', 'unidade_medida': 'Frascos', 'stock_minimo': 150, 'stock_critico': 40},
        {'codigo': 'EQP001', 'nome': 'Luvas Descartáveis', 'tipo': 'Equipamento', 'unidade_medida': 'Caixas', 'stock_minimo': 50, 'stock_critico': 15},
        {'codigo': 'EQP002', 'nome': 'Seringas 5ml', 'tipo': 'Equipamento', 'unidade_medida': 'Unidades', 'stock_minimo': 500, 'stock_critico': 100},
        {'codigo': 'EQP003', 'nome': 'Máscaras Cirúrgicas', 'tipo': 'Equipamento', 'unidade_medida': 'Caixas', 'stock_minimo': 30, 'stock_critico': 10},
        {'codigo': 'EQP004', 'nome': 'Testes Rápidos HIV', 'tipo': 'Equipamento', 'unidade_medida': 'Kits', 'stock_minimo': 200, 'stock_critico': 50},
        {'codigo': 'EQP005', 'nome': 'Testes Rápidos Malária', 'tipo': 'Equipamento', 'unidade_medida': 'Kits', 'stock_minimo': 300, 'stock_critico': 80}
    ]
    
    with app.app_context():
        for p in produtos:
            if not Produto.query.filter_by(codigo=p['codigo']).first():
                db.session.add(Produto(**p))
        db.session.commit()
    print("Produtos criados!")

def criar_stock_inicial(app, db):
    from models import UnidadeSanitaria, Produto, Stock
    print("Criando stock inicial...")
    
    with app.app_context():
        unidades = UnidadeSanitaria.query.all()
        produtos = Produto.query.all()
        
        for unidade in unidades:
            for produto in produtos:
                if not Stock.query.filter_by(unidade_id=unidade.id, produto_id=produto.id).first():
                    qtd = random.choice([0, 5, 15, 30, 50, 80, 100, 150])
                    lote = f"LOT{random.randint(1000, 9999)}"
                    validade = datetime.now().date() + timedelta(days=random.randint(30, 365))
                    
                    stock = Stock(
                        unidade_id=unidade.id, produto_id=produto.id,
                        quantidade=qtd, lote=lote, data_validade=validade
                    )
                    db.session.add(stock)
        db.session.commit()
    print("Stock inicial criado!")

def criar_alertas_iniciais(app, db):
    from models import Stock, Produto, Alerta
    print("Gerando alertas...")
    
    with app.app_context():
        stocks = db.session.query(Stock, Produto).join(Produto).all()
        
        for s in stocks:
            if s.Stock.quantidade <= s.Produto.stock_critico:
                alerta = Alerta(
                    unidade_id=s.Stock.unidade_id,
                    produto_id=s.Stock.produto_id,
                    tipo='STOCK_CRITICO',
                    nivel='CRITICO',
                    mensagem=f'{s.Produto.nome} com apenas {s.Stock.quantidade} unidades!'
                )
                db.session.add(alerta)
        db.session.commit()
    print("Alertas gerados!")

def criar_fornecedores(app, db):
    from models import Fornecedor
    print("Criando fornecedores...")
    
    fornecedores = [
        {'nome': 'Central de Medicamentos (CMAM)', 'nuit': '400000001'},
        {'nome': 'Farmácia Nacional', 'nuit': '400000002'},
        {'nome': 'UNICEF Moçambique', 'nuit': '400000003'}
    ]
    
    with app.app_context():
        for f in fornecedores:
            if not Fornecedor.query.filter_by(nome=f['nome']).first():
                db.session.add(Fornecedor(**f))
        db.session.commit()
    print("Fornecedores criados!")

def inicializar_banco():
    print("\n" + "="*50)
    print("INICIALIZANDO BANCO DE DADOS")
    print("Sistema de Gestão de Medicamentos - MISAU")
    print("="*50 + "\n")
    
    from app import app
    from models import db
    
    criar_tabelas(app, db)
    criar_usuarios_iniciais(app, db)
    criar_categorias(app, db)
    criar_unidades_sanitarias(app, db)
    criar_produtos(app, db)
    criar_fornecedores(app, db)
    criar_stock_inicial(app, db)
    criar_alertas_iniciais(app, db)
    
    print("\n" + "="*50)
    print("BANCO DE DADOS INICIALIZADO COM SUCESSO!")
    print("="*50)
    print("\nCredenciais de acesso:")
    print("  Admin: admin@misau.gov.mz / Admin@123")
    print("  MISAU: gestor@misau.gov.mz / Misau@123")
    print("  DPS:   dps.maputo@misau.gov.mz / Dps@123")
    print("\nAcesse: http://localhost:5000")
    print("="*50 + "\n")

if __name__ == '__main__':
    inicializar_banco()