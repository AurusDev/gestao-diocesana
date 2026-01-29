"""
Versão simplificada do gerador de PDF que não requer WeasyPrint/GTK3
Útil para testes ou quando GTK3 não está instalado
"""
from io import BytesIO
from datetime import datetime
from flask import render_template


def gerar_relatorio_pdf(mes):
    """
    Gera relatório mensal em PDF (versão simplificada sem WeasyPrint)
    
    Args:
        mes (str): Mês no formato YYYY-MM
        
    Returns:
        BytesIO: Arquivo PDF em memória (placeholder nesta versão)
    """
    # Import calculations
    from utils.calculations import calcular_resumo_mensal, obter_transacoes_por_tipo
    
    # Calcula resumo financeiro
    resumo = calcular_resumo_mensal(mes)
    
    # Busca transações por tipo
    entradas = obter_transacoes_por_tipo(mes, ['ARRECADACAO', 'DOACAO'])
    saidas = obter_transacoes_por_tipo(mes, ['SAIDA'])
    
    # Cria um buffer com mensagem de aviso
    content = f"""
RELATÓRIO FINANCEIRO - {mes}
================================

NOTA: A exportação PDF completa requer a instalação do GTK3 Runtime.
Para instruções de instalação, consulte o README.md

RESUMO DO MÊS:
- Saldo Inicial: {resumo['saldo_inicial']}
- Total Entradas: {resumo['total_entradas']}
- Total Saídas: {resumo['total_saidas']}
- Saldo Final: {resumo['saldo_final']}

ENTRADAS ({len(entradas)}):
"""
    
    for t in entradas:
        content += f"\n  {t.data_lancamento.strftime('%d/%m/%Y')} - {t.descricao} ({t.tipo}): R$ {t.valor_reais:.2f}"
    
    content += f"\n\nSAÍDAS ({len(saidas)}):"
    
    for t in saidas:
        content += f"\n  {t.data_lancamento.strftime('%d/%m/%Y')} - {t.descricao} ({t.categoria}): R$ {t.valor_reais:.2f}"
    
    content += f"\n\nGerado em: {datetime.now().strftime('%d/%m/%Y às %H:%M')}\n"
    
    # Retorna como arquivo de texto (placeholder)
    buffer = BytesIO(content.encode('utf-8'))
    buffer.seek(0)
    
    return buffer
