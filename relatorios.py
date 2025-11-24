# relatorios.py - Geração de Relatórios PDF para DPS e MISAU
from flask import Blueprint, request, jsonify, send_file
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from datetime import datetime, timedelta
from io import BytesIO

relatorios_bp = Blueprint('relatorios', __name__)

def get_estilos():
    estilos = getSampleStyleSheet()
    estilos.add(ParagraphStyle(
        name='TituloRelatorio',
        fontSize=18, fontName='Helvetica-Bold',
        alignment=TA_CENTER, spaceAfter=20
    ))
    estilos.add(ParagraphStyle(
        name='Subtitulo',
        fontSize=12, fontName='Helvetica-Bold',
        alignment=TA_LEFT, spaceAfter=10, spaceBefore=15
    ))
    estilos.add(ParagraphStyle(
        name='Info',
        fontSize=10, fontName='Helvetica',
        alignment=TA_LEFT, spaceAfter=5
    ))
    return estilos

def criar_cabecalho(elementos, titulo, subtitulo, estilos):
    elementos.append(Paragraph("REPÚBLICA DE MOÇAMBIQUE", estilos['Info']))
    elementos.append(Paragraph("MINISTÉRIO DA SAÚDE - MISAU", estilos['Info']))
    elementos.append(Spacer(1, 0.5*cm))
    elementos.append(Paragraph(titulo, estilos['TituloRelatorio']))
    elementos.append(Paragraph(subtitulo, estilos['Info']))
    elementos.append(Paragraph(f"Data de Geração: {datetime.now().strftime('%d/%m/%Y %H:%M')}", estilos['Info']))
    elementos.append(Spacer(1, 1*cm))

def estilo_tabela():
    return TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1e40af')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.white),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f3f4f6')])
    ])

@relatorios_bp.route('/api/relatorios/pdf/stock-provincia', methods=['GET'])
def relatorio_stock_provincia_pdf():
    from models import db, UnidadeSanitaria, Produto, Stock
    
    provincia = request.args.get('provincia')
    
    query = db.session.query(
        UnidadeSanitaria.provincia,
        UnidadeSanitaria.nome.label('unidade'),
        Produto.nome.label('produto'),
        Stock.quantidade,
        Produto.stock_minimo,
        Stock.data_validade
    ).join(Stock, Stock.unidade_id == UnidadeSanitaria.id
    ).join(Produto, Produto.id == Stock.produto_id)
    
    if provincia:
        query = query.filter(UnidadeSanitaria.provincia == provincia)
    
    dados = query.order_by(UnidadeSanitaria.provincia, UnidadeSanitaria.nome).all()
    
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=1.5*cm, leftMargin=1.5*cm)
    elementos = []
    estilos = get_estilos()
    
    titulo = f"Relatório de Stock - {provincia}" if provincia else "Relatório Nacional de Stock"
    criar_cabecalho(elementos, titulo, "Direcção Provincial de Saúde", estilos)
    
    tabela_dados = [['Província', 'Unidade Sanitária', 'Produto', 'Qtd', 'Mín', 'Validade']]
    for d in dados:
        status = '⚠️' if d.quantidade <= d.stock_minimo else ''
        validade = d.data_validade.strftime('%d/%m/%Y') if d.data_validade else '-'
        tabela_dados.append([d.provincia, d.unidade, d.produto, f"{d.quantidade} {status}", d.stock_minimo, validade])
    
    if len(tabela_dados) > 1:
        tabela = Table(tabela_dados, colWidths=[2.5*cm, 4*cm, 4*cm, 2*cm, 1.5*cm, 2.5*cm])
        tabela.setStyle(estilo_tabela())
        elementos.append(tabela)
    else:
        elementos.append(Paragraph("Nenhum dado encontrado.", estilos['Info']))
    
    elementos.append(Spacer(1, 1*cm))
    elementos.append(Paragraph("RESUMO", estilos['Subtitulo']))
    total_itens = len(dados)
    itens_criticos = sum(1 for d in dados if d.quantidade <= d.stock_minimo)
    elementos.append(Paragraph(f"Total de registros: {total_itens}", estilos['Info']))
    elementos.append(Paragraph(f"Itens em situação crítica: {itens_criticos}", estilos['Info']))
    
    doc.build(elementos)
    buffer.seek(0)
    
    filename = f"stock_{provincia or 'nacional'}_{datetime.now().strftime('%Y%m%d')}.pdf"
    return send_file(buffer, mimetype='application/pdf', as_attachment=True, download_name=filename)

@relatorios_bp.route('/api/relatorios/pdf/produtos-criticos', methods=['GET'])
def relatorio_produtos_criticos_pdf():
    from models import db, UnidadeSanitaria, Produto, Stock
    
    dados = db.session.query(
        UnidadeSanitaria.provincia,
        UnidadeSanitaria.nome.label('unidade'),
        UnidadeSanitaria.telefone,
        Produto.codigo,
        Produto.nome.label('produto'),
        Stock.quantidade,
        Produto.stock_critico,
        Produto.stock_minimo
    ).join(Stock, Stock.unidade_id == UnidadeSanitaria.id
    ).join(Produto, Produto.id == Stock.produto_id
    ).filter(Stock.quantidade <= Produto.stock_critico
    ).order_by(Stock.quantidade, UnidadeSanitaria.provincia).all()
    
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=1.5*cm, leftMargin=1.5*cm)
    elementos = []
    estilos = get_estilos()
    
    criar_cabecalho(elementos, "RELATÓRIO DE PRODUTOS CRÍTICOS", 
                   "Alerta Nacional - Ação Urgente Necessária", estilos)
    
    elementos.append(Paragraph(
        f"ATENÇÃO: {len(dados)} produtos em situação CRÍTICA requerem ação imediata!",
        ParagraphStyle(name='Alerta', fontSize=12, textColor=colors.red, fontName='Helvetica-Bold')
    ))
    elementos.append(Spacer(1, 0.5*cm))
    
    tabela_dados = [['Província', 'Unidade', 'Código', 'Produto', 'Qtd Atual', 'Nível Crítico']]
    for d in dados:
        tabela_dados.append([d.provincia, d.unidade, d.codigo, d.produto, d.quantidade, d.stock_critico])
    
    if len(tabela_dados) > 1:
        tabela = Table(tabela_dados, colWidths=[2.5*cm, 4*cm, 2*cm, 4*cm, 2*cm, 2*cm])
        estilo = estilo_tabela()
        for i, d in enumerate(dados, start=1):
            if d.quantidade == 0:
                estilo.add('BACKGROUND', (0, i), (-1, i), colors.HexColor('#fecaca'))
        tabela.setStyle(estilo)
        elementos.append(tabela)
    
    elementos.append(Spacer(1, 1*cm))
    elementos.append(Paragraph("RESUMO POR PROVÍNCIA", estilos['Subtitulo']))
    
    provincias = {}
    for d in dados:
        provincias[d.provincia] = provincias.get(d.provincia, 0) + 1
    
    for prov, count in sorted(provincias.items(), key=lambda x: -x[1]):
        elementos.append(Paragraph(f"• {prov}: {count} produtos críticos", estilos['Info']))
    
    doc.build(elementos)
    buffer.seek(0)
    
    return send_file(buffer, mimetype='application/pdf', as_attachment=True,
                    download_name=f"produtos_criticos_{datetime.now().strftime('%Y%m%d')}.pdf")

@relatorios_bp.route('/api/relatorios/pdf/movimentacoes', methods=['GET'])
def relatorio_movimentacoes_pdf():
    from models import db, Movimentacao, Produto, UnidadeSanitaria
    
    dias = int(request.args.get('dias', 30))
    unidade_id = request.args.get('unidade_id')
    
    data_inicio = datetime.utcnow() - timedelta(days=dias)
    
    query = db.session.query(
        Movimentacao, Produto, UnidadeSanitaria
    ).join(Produto, Produto.id == Movimentacao.produto_id
    ).join(UnidadeSanitaria, UnidadeSanitaria.id == Movimentacao.unidade_id
    ).filter(Movimentacao.criado_em >= data_inicio)
    
    if unidade_id:
        query = query.filter(Movimentacao.unidade_id == unidade_id)
    
    movs = query.order_by(Movimentacao.criado_em.desc()).all()
    
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=1.5*cm, leftMargin=1.5*cm)
    elementos = []
    estilos = get_estilos()
    
    criar_cabecalho(elementos, f"RELATÓRIO DE MOVIMENTAÇÕES", 
                   f"Período: Últimos {dias} dias", estilos)
    
    entradas = sum(1 for m in movs if m.Movimentacao.tipo == 'ENTRADA')
    saidas = sum(1 for m in movs if m.Movimentacao.tipo == 'SAIDA')
    qtd_entrada = sum(m.Movimentacao.quantidade for m in movs if m.Movimentacao.tipo == 'ENTRADA')
    qtd_saida = sum(m.Movimentacao.quantidade for m in movs if m.Movimentacao.tipo == 'SAIDA')
    
    elementos.append(Paragraph(f"Total de movimentações: {len(movs)}", estilos['Info']))
    elementos.append(Paragraph(f"Entradas: {entradas} ({qtd_entrada} unidades)", estilos['Info']))
    elementos.append(Paragraph(f"Saídas: {saidas} ({qtd_saida} unidades)", estilos['Info']))
    elementos.append(Spacer(1, 0.5*cm))
    
    tabela_dados = [['Data', 'Unidade', 'Produto', 'Tipo', 'Qtd', 'Motivo']]
    for m in movs[:100]:
        tabela_dados.append([
            m.Movimentacao.criado_em.strftime('%d/%m/%Y'),
            m.UnidadeSanitaria.nome[:20], m.Produto.nome[:25],
            m.Movimentacao.tipo, m.Movimentacao.quantidade,
            (m.Movimentacao.motivo or '-')[:20]
        ])
    
    if len(tabela_dados) > 1:
        tabela = Table(tabela_dados, colWidths=[2*cm, 3.5*cm, 4*cm, 2*cm, 1.5*cm, 3.5*cm])
        tabela.setStyle(estilo_tabela())
        elementos.append(tabela)
    
    doc.build(elementos)
    buffer.seek(0)
    
    return send_file(buffer, mimetype='application/pdf', as_attachment=True,
                    download_name=f"movimentacoes_{dias}dias_{datetime.now().strftime('%Y%m%d')}.pdf")

@relatorios_bp.route('/api/relatorios/pdf/validades', methods=['GET'])
def relatorio_validades_pdf():
    from models import db, Stock, Produto, UnidadeSanitaria
    
    dias = int(request.args.get('dias', 90))
    data_limite = datetime.now().date() + timedelta(days=dias)
    
    dados = db.session.query(
        UnidadeSanitaria.provincia, UnidadeSanitaria.nome.label('unidade'),
        Produto.nome.label('produto'), Produto.codigo,
        Stock.quantidade, Stock.lote, Stock.data_validade
    ).join(Stock, Stock.unidade_id == UnidadeSanitaria.id
    ).join(Produto, Produto.id == Stock.produto_id
    ).filter(Stock.data_validade <= data_limite, Stock.data_validade >= datetime.now().date()
    ).order_by(Stock.data_validade).all()
    
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=1.5*cm, leftMargin=1.5*cm)
    elementos = []
    estilos = get_estilos()
    
    criar_cabecalho(elementos, "RELATÓRIO DE VALIDADES", 
                   f"Produtos a vencer nos próximos {dias} dias", estilos)
    
    elementos.append(Paragraph(f"Total de itens: {len(dados)}", estilos['Info']))
    elementos.append(Spacer(1, 0.5*cm))
    
    tabela_dados = [['Província', 'Unidade', 'Produto', 'Lote', 'Qtd', 'Validade', 'Dias']]
    for d in dados:
        dias_rest = (d.data_validade - datetime.now().date()).days
        tabela_dados.append([
            d.provincia, d.unidade[:20], d.produto[:20],
            d.lote or '-', d.quantidade,
            d.data_validade.strftime('%d/%m/%Y'), dias_rest
        ])
    
    if len(tabela_dados) > 1:
        tabela = Table(tabela_dados, colWidths=[2.5*cm, 3*cm, 3.5*cm, 2*cm, 1.5*cm, 2.5*cm, 1.5*cm])
        tabela.setStyle(estilo_tabela())
        elementos.append(tabela)
    
    doc.build(elementos)
    buffer.seek(0)
    
    return send_file(buffer, mimetype='application/pdf', as_attachment=True,
                    download_name=f"validades_{dias}dias_{datetime.now().strftime('%Y%m%d')}.pdf")