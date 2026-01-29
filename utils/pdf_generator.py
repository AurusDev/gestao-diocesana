"""
Gerador de relatórios PDF para o sistema Gestão Diocesana usando xhtml2pdf
"""
from io import BytesIO
from datetime import datetime
from flask import render_template
from xhtml2pdf import pisa
from utils.calculations import calcular_resumo_mensal, obter_transacoes_por_tipo


def gerar_relatorio_pdf(mes):
    """
    Gera relatório mensal em PDF usando xhtml2pdf
    
    Args:
        mes (str): Mês no formato YYYY-MM
        
    Returns:
        BytesIO: Arquivo PDF em memória
    """
    # Calcula resumo financeiro
    resumo = calcular_resumo_mensal(mes)
    
    # Busca transações por tipo
    entradas = obter_transacoes_por_tipo(mes, ['ARRECADACAO', 'DOACAO'])
    saidas = obter_transacoes_por_tipo(mes, ['SAIDA'])
    
    # Renderiza template HTML
    html_string = render_template(
        'pdf_report.html',
        mes=mes,
        resumo=resumo,
        entradas=entradas,
        saidas=saidas,
        now=datetime.now()
    )
    
    # Prepara o buffer de saída
    result = BytesIO()
    
    # Converte HTML para PDF
    pisa_status = pisa.CreatePDF(
        html_string,                # o HTML para converter
        dest=result                 # o buffer de destino
    )
    
    # Verifica erros
    if pisa_status.err:
        raise Exception(f"Erro ao gerar PDF: {pisa_status.err}")
    
    # Prepara o buffer para leitura
    result.seek(0)
    return result
