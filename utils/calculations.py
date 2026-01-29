"""
Utilitários para cálculos financeiros do sistema Gestão Diocesana
"""
from datetime import datetime, date
from dateutil.relativedelta import relativedelta
from models import Transaction
from sqlalchemy import func


def formatar_moeda(valor_centavos):
    """
    Formata valor em centavos para string em reais (R$)
    
    Args:
        valor_centavos (int): Valor em centavos
        
    Returns:
        str: Valor formatado (ex: "R$ 1.234,56")
    """
    if valor_centavos is None:
        return "R$ 0,00"
    
    valor_reais = valor_centavos / 100
    # Formata com separador de milhares e 2 casas decimais
    return f"R$ {valor_reais:,.2f}".replace(',', '_').replace('.', ',').replace('_', '.')


def converter_para_centavos(valor_string):
    """
    Converte string de valor em reais para centavos
    
    Args:
        valor_string (str): Valor em formato string (ex: "1.234,56" ou "R$ 1.234,56")
        
    Returns:
        int: Valor em centavos
    """
    # Remove símbolos e espaços
    valor_limpo = valor_string.replace('R$', '').replace(' ', '').strip()
    
    # Remove separadores de milhares (.) e substitui vírgula decimal por ponto
    valor_limpo = valor_limpo.replace('.', '').replace(',', '.')
    
    # Converte para float e depois para centavos
    try:
        valor_float = float(valor_limpo)
        return int(valor_float * 100)
    except ValueError:
        return 0


def obter_mes_anterior(mes):
    """
    Retorna o mês anterior no formato YYYY-MM
    
    Args:
        mes (str): Mês no formato YYYY-MM
        
    Returns:
        str: Mês anterior no formato YYYY-MM
    """
    ano, mes_num = map(int, mes.split('-'))
    data = date(ano, mes_num, 1)
    mes_anterior = data - relativedelta(months=1)
    return mes_anterior.strftime('%Y-%m')


def obter_saldo_inicial(mes):
    """
    Calcula o saldo inicial do mês baseado no saldo final do mês anterior
    
    Args:
        mes (str): Mês no formato YYYY-MM
        
    Returns:
        int: Saldo inicial em centavos
    """
    mes_anterior = obter_mes_anterior(mes)
    resumo_anterior = calcular_resumo_mensal(mes_anterior)
    return resumo_anterior['saldo_final_centavos']


def calcular_resumo_mensal(mes):
    """
    Calcula o resumo financeiro completo de um mês
    
    Args:
        mes (str): Mês no formato YYYY-MM
        
    Returns:
        dict: Resumo com todos os totais e saldos
    """
    # Busca transações do mês
    transacoes = Transaction.query.filter_by(mes_competencia=mes).all()
    
    # Calcula subtotais por tipo
    subtotal_arrecadacao = sum(
        t.valor_centavos for t in transacoes if t.tipo == 'ARRECADACAO'
    )
    subtotal_doacao = sum(
        t.valor_centavos for t in transacoes if t.tipo == 'DOACAO'
    )
    total_saidas = sum(
        t.valor_centavos for t in transacoes if t.tipo == 'SAIDA'
    )
    
    # Calcula totais
    total_entradas = subtotal_arrecadacao + subtotal_doacao
    
    # Busca saldo inicial (saldo final do mês anterior)
    mes_anterior = obter_mes_anterior(mes)
    
    # Recursão com proteção: se não houver transações no mês anterior, retorna 0
    transacoes_mes_anterior = Transaction.query.filter_by(mes_competencia=mes_anterior).first()
    if transacoes_mes_anterior:
        saldo_inicial = obter_saldo_inicial(mes)
    else:
        saldo_inicial = 0
    
    # Calcula saldo final
    saldo_final = saldo_inicial + total_entradas - total_saidas
    
    return {
        'mes': mes,
        'saldo_inicial_centavos': saldo_inicial,
        'subtotal_arrecadacao_centavos': subtotal_arrecadacao,
        'subtotal_doacao_centavos': subtotal_doacao,
        'total_entradas_centavos': total_entradas,
        'total_saidas_centavos': total_saidas,
        'saldo_final_centavos': saldo_final,
        # Formatos para exibição
        'saldo_inicial': formatar_moeda(saldo_inicial),
        'subtotal_arrecadacao': formatar_moeda(subtotal_arrecadacao),
        'subtotal_doacao': formatar_moeda(subtotal_doacao),
        'total_entradas': formatar_moeda(total_entradas),
        'total_saidas': formatar_moeda(total_saidas),
        'saldo_final': formatar_moeda(saldo_final)
    }


def obter_transacoes_por_tipo(mes, tipos):
    """
    Busca transações filtradas por tipo(s)
    
    Args:
        mes (str): Mês no formato YYYY-MM
        tipos (list): Lista de tipos a filtrar
        
    Returns:
        list: Lista de transações
    """
    return Transaction.query.filter(
        Transaction.mes_competencia == mes,
        Transaction.tipo.in_(tipos)
    ).order_by(Transaction.data_lancamento.desc()).all()


def calcular_variacao_percentual(mes):
    """
    Calcula a variação percentual dos totais em relação ao mês anterior
    
    Args:
        mes (str): Mês no formato YYYY-MM
        
    Returns:
        dict: Variações percentuais de entradas e saídas
    """
    resumo_atual = calcular_resumo_mensal(mes)
    mes_anterior = obter_mes_anterior(mes)
    resumo_anterior = calcular_resumo_mensal(mes_anterior)
    
    # Calcula variação de entradas
    if resumo_anterior['total_entradas_centavos'] > 0:
        var_entradas = (
            (resumo_atual['total_entradas_centavos'] - resumo_anterior['total_entradas_centavos']) /
            resumo_anterior['total_entradas_centavos'] * 100
        )
    else:
        var_entradas = 0 if resumo_atual['total_entradas_centavos'] == 0 else 100
    
    # Calcula variação de saídas
    if resumo_anterior['total_saidas_centavos'] > 0:
        var_saidas = (
            (resumo_atual['total_saidas_centavos'] - resumo_anterior['total_saidas_centavos']) /
            resumo_anterior['total_saidas_centavos'] * 100
        )
    else:
        var_saidas = 0 if resumo_atual['total_saidas_centavos'] == 0 else 100
    
    return {
        'variacao_entradas': var_entradas,
        'variacao_saidas': var_saidas
    }
