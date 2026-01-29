"""
Rotas da aplicação Gestão Diocesana
"""
from datetime import datetime, date
from flask import Blueprint, render_template, request, jsonify, redirect, url_for, send_file
from models import db, Transaction
from utils.calculations import (
    calcular_resumo_mensal,
    obter_transacoes_por_tipo,
    converter_para_centavos,
    calcular_variacao_percentual
)

# Importa gerador de relatórios PDF (xhtml2pdf)
from utils.pdf_generator import gerar_relatorio_pdf
PDF_AVAILABLE = True

# Blueprint principal
main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def index():
    """Redireciona para o dashboard do mês atual"""
    mes_atual = date.today().strftime('%Y-%m')
    return redirect(url_for('main.dashboard', mes=mes_atual))


@main_bp.route('/mes/<mes>')
def dashboard(mes):
    """
    Dashboard mensal com resumo financeiro e transações
    
    Args:
        mes (str): Mês no formato YYYY-MM
    """
    # Busca termo de pesquisa
    search_term = request.args.get('search', '').strip()
    
    # Calcula resumo financeiro
    resumo = calcular_resumo_mensal(mes)
    
    # Calcula variações percentuais
    variacoes = calcular_variacao_percentual(mes)
    resumo.update(variacoes)
    
    # Busca transações
    if search_term:
        # Filtra por termo de busca
        entradas = Transaction.query.filter(
            Transaction.mes_competencia == mes,
            Transaction.tipo.in_(['ARRECADACAO', 'DOACAO']),
            Transaction.descricao.ilike(f'%{search_term}%')
        ).order_by(Transaction.data_lancamento.desc()).all()
        
        saidas = Transaction.query.filter(
            Transaction.mes_competencia == mes,
            Transaction.tipo == 'SAIDA',
            Transaction.descricao.ilike(f'%{search_term}%')
        ).order_by(Transaction.data_lancamento.desc()).all()
    else:
        entradas = obter_transacoes_por_tipo(mes, ['ARRECADACAO', 'DOACAO'])
        saidas = obter_transacoes_por_tipo(mes, ['SAIDA'])
    
    # Gera lista de meses para sidebar (últimos 12 meses + próximos 12)
    meses_sidebar = gerar_lista_meses()
    
    # Formata mês para exibição
    mes_display = formatar_mes_display(mes)
    
    # Calcula mês anterior para exibir nas variações
    from utils.calculations import obter_mes_anterior
    mes_anterior_codigo = obter_mes_anterior(mes)
    mes_anterior_display = formatar_mes_display(mes_anterior_codigo)
    
    return render_template(
        'dashboard.html',
        mes=mes,
        mes_display=mes_display,
        mes_anterior=mes_anterior_display,
        resumo=resumo,
        entradas=entradas,
        saidas=saidas,
        meses_sidebar=meses_sidebar,
        search_term=search_term
    )


@main_bp.route('/transactions', methods=['POST'])
def create_transaction():
    """Cria uma nova transação"""
    try:
        data = request.get_json()
        
        # Validações
        if not data.get('descricao'):
            return jsonify({'error': 'Descrição é obrigatória'}), 400
        
        if not data.get('tipo'):
            return jsonify({'error': 'Tipo é obrigatório'}), 400
        
        if data['tipo'] not in ['ARRECADACAO', 'DOACAO', 'SAIDA']:
            return jsonify({'error': 'Tipo inválido'}), 400
        
        if data['tipo'] == 'SAIDA' and not data.get('categoria'):
            return jsonify({'error': 'Categoria é obrigatória para saídas'}), 400
        
        # Converte valor
        valor_centavos = data.get('valor_centavos')
        if valor_centavos is None or valor_centavos <= 0:
            return jsonify({'error': 'Valor deve ser maior que zero'}), 400
        
        # Converte datas
        try:
            data_lancamento = datetime.strptime(data['data_lancamento'], '%Y-%m-%d').date()
        except (ValueError, KeyError):
            return jsonify({'error': 'Data de lançamento inválida'}), 400
        
        # Cria transação
        transaction = Transaction(
            data_lancamento=data_lancamento,
            mes_competencia=data['mes_competencia'],
            descricao=data['descricao'],
            tipo=data['tipo'],
            categoria=data.get('categoria'),
            valor_centavos=valor_centavos
        )
        
        db.session.add(transaction)
        db.session.commit()
        
        return jsonify({
            'message': 'Lançamento criado com sucesso',
            'transaction': transaction.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@main_bp.route('/transactions/<int:transaction_id>', methods=['PUT'])
def update_transaction(transaction_id):
    """Atualiza uma transação existente"""
    try:
        transaction = Transaction.query.get_or_404(transaction_id)
        data = request.get_json()
        
        # Atualiza campos
        if 'descricao' in data:
            transaction.descricao = data['descricao']
        
        if 'tipo' in data:
            if data['tipo'] not in ['ARRECADACAO', 'DOACAO', 'SAIDA']:
                return jsonify({'error': 'Tipo inválido'}), 400
            transaction.tipo = data['tipo']
        
        if 'categoria' in data:
            transaction.categoria = data['categoria']
        
        if 'valor_centavos' in data:
            if data['valor_centavos'] <= 0:
                return jsonify({'error': 'Valor deve ser maior que zero'}), 400
            transaction.valor_centavos = data['valor_centavos']
        
        if 'data_lancamento' in data:
            try:
                transaction.data_lancamento = datetime.strptime(
                    data['data_lancamento'], '%Y-%m-%d'
                ).date()
            except ValueError:
                return jsonify({'error': 'Data de lançamento inválida'}), 400
        
        if 'mes_competencia' in data:
            transaction.mes_competencia = data['mes_competencia']
        
        db.session.commit()
        
        return jsonify({
            'message': 'Lançamento atualizado com sucesso',
            'transaction': transaction.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@main_bp.route('/transactions/<int:transaction_id>', methods=['DELETE'])
def delete_transaction(transaction_id):
    """Exclui uma transação"""
    try:
        transaction = Transaction.query.get_or_404(transaction_id)
        mes = transaction.mes_competencia
        
        db.session.delete(transaction)
        db.session.commit()
        
        return jsonify({
            'message': 'Lançamento excluído com sucesso',
            'mes': mes
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@main_bp.route('/mes/<mes>/delete', methods=['DELETE'])
def delete_month_history(mes):
    """Exclui todo o histórico de transações de um mês específico"""
    try:
        # Busca todas as transações do mês
        transactions = Transaction.query.filter_by(mes_competencia=mes).all()
        count = len(transactions)
        
        if count == 0:
            return jsonify({'error': 'Nenhuma transação encontrada para este mês'}), 404
        
        # Exclui todas as transações
        for transaction in transactions:
            db.session.delete(transaction)
        
        db.session.commit()
        
        return jsonify({
            'message': f'Histórico de {formatar_mes_display(mes)} excluído com sucesso',
            'count': count
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@main_bp.route('/mes/<mes>/export.pdf')
def export_pdf(mes):
    """Exporta relatório mensal em PDF"""
    try:
        # Gera PDF
        pdf_buffer = gerar_relatorio_pdf(mes)
        
        # Nome do arquivo (txt se não tiver WeasyPrint)
        if PDF_AVAILABLE:
            filename = f'relatorio_financeiro_{mes}.pdf'
            mimetype = 'application/pdf'
        else:
            filename = f'relatorio_financeiro_{mes}.txt'
            mimetype = 'text/plain'
        
        return send_file(
            pdf_buffer,
            mimetype=mimetype,
            as_attachment=True,
            download_name=filename
        )
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def gerar_lista_meses():
    """Gera lista de meses para sidebar (apenas meses com transações)"""
    # Busca todos os meses únicos que possuem transações
    meses_com_transacoes = db.session.query(Transaction.mes_competencia).distinct().order_by(Transaction.mes_competencia).all()
    
    meses = []
    for (mes_competencia,) in meses_com_transacoes:
        meses.append({
            'value': mes_competencia,
            'label': formatar_mes_display(mes_competencia)
        })
    
    return meses


def formatar_mes_display(mes):
    """Formata mês para exibição (ex: 'Outubro 2023')"""
    meses_pt = {
        '01': 'Janeiro', '02': 'Fevereiro', '03': 'Março', '04': 'Abril',
        '05': 'Maio', '06': 'Junho', '07': 'Julho', '08': 'Agosto',
        '09': 'Setembro', '10': 'Outubro', '11': 'Novembro', '12': 'Dezembro'
    }
    
    ano, mes_num = mes.split('-')
    return f'{meses_pt[mes_num]} {ano}'
