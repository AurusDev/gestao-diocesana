"""
Script de seed para popular o banco de dados com dados exemplo
Execução: python seed.py
"""
from app import create_app
from models import db, Transaction
from datetime import date, timedelta

def seed_database():
    """Popula o banco de dados com dados exemplo"""
    
    app = create_app()
    
    with app.app_context():
        # Limpa dados existentes (cuidado em produção!)
        print("Limpando dados existentes...")
        Transaction.query.delete()
        db.session.commit()
        
        print("Inserindo dados exemplo...")
        
        # Transações de Outubro 2023 (conforme mockup)
        transacoes_outubro = [
            # Entradas - Arrecadação
            Transaction(
                data_lancamento=date(2023, 10, 5),
                mes_competencia='2023-10',
                descricao='Dízimo Paroquial',
                tipo='ARRECADACAO',
                valor_centavos=420000,  # R$ 4.200,00
                categoria=None
            ),
            # Entradas - Doação
            Transaction(
                data_lancamento=date(2023, 10, 12),
                mes_competencia='2023-10',
                descricao='Doação Anônima Reforma',
                tipo='DOACAO',
                valor_centavos=120000,  # R$ 1.200,00
                categoria=None
            ),
            # Saídas
            Transaction(
                data_lancamento=date(2023, 10, 2),
                mes_competencia='2023-10',
                descricao='Manutenção Predial',
                tipo='SAIDA',
                valor_centavos=150000,  # R$ 1.500,00
                categoria='Infraestrutura'
            ),
            Transaction(
                data_lancamento=date(2023, 10, 10),
                mes_competencia='2023-10',
                descricao='Energia Elétrica',
                tipo='SAIDA',
                valor_centavos=82000,  # R$ 820,00
                categoria='Utilidades'
            ),
            Transaction(
                data_lancamento=date(2023, 10, 15),
                mes_competencia='2023-10',
                descricao='Material de Escritório',
                tipo='SAIDA',
                valor_centavos=30000,  # R$ 300,00
                categoria='Administrativo'
            ),
            Transaction(
                data_lancamento=date(2023, 10, 20),
                mes_competencia='2023-10',
                descricao='Internet/Telefonia',
                tipo='SAIDA',
                valor_centavos=50000,  # R$ 500,00
                categoria='Comunicação'
            ),
        ]
        
        # Transações de Setembro 2023 (para testar saldo inicial)
        transacoes_setembro = [
            Transaction(
                data_lancamento=date(2023, 9, 8),
                mes_competencia='2023-09',
                descricao='Dízimo Paroquial',
                tipo='ARRECADACAO',
                valor_centavos=380000,  # R$ 3.800,00
                categoria=None
            ),
            Transaction(
                data_lancamento=date(2023, 9, 15),
                mes_competencia='2023-09',
                descricao='Doação Festa Padroeiro',
                tipo='DOACAO',
                valor_centavos=550000,  # R$ 5.500,00
                categoria=None
            ),
            Transaction(
                data_lancamento=date(2023, 9, 5),
                mes_competencia='2023-09',
                descricao='Reforma Capela',
                tipo='SAIDA',
                valor_centavos=720000,  # R$ 7.200,00
                categoria='Infraestrutura'
            ),
            Transaction(
                data_lancamento=date(2023, 9, 10),
                mes_competencia='2023-09',
                descricao='Energia Elétrica',
                tipo='SAIDA',
                valor_centavos=75000,  # R$ 750,00
                categoria='Utilidades'
            ),
        ]
        
        # Transações de Agosto 2023 (saldo inicial para setembro)
        transacoes_agosto = [
            Transaction(
                data_lancamento=date(2023, 8, 6),
                mes_competencia='2023-08',
                descricao='Dízimo Paroquial',
                tipo='ARRECADACAO',
                valor_centavos=400000,  # R$ 4.000,00
                categoria=None
            ),
            Transaction(
                data_lancamento=date(2023, 8, 20),
                mes_competencia='2023-08',
                descricao='Doação Comunidade',
                tipo='DOACAO',
                valor_centavos=200000,  # R$ 2.000,00
                categoria=None
            ),
            Transaction(
                data_lancamento=date(2023, 8, 5),
                mes_competencia='2023-08',
                descricao='Manutenção Elétrica',
                tipo='SAIDA',
                valor_centavos=180000,  # R$ 1.800,00
                categoria='Infraestrutura'
            ),
            Transaction(
                data_lancamento=date(2023, 8, 15),
                mes_competencia='2023-08',
                descricao='Material Litúrgico',
                tipo='SAIDA',
                valor_centavos=95000,  # R$ 950,00
                categoria='Liturgia'
            ),
        ]
        
        # Adiciona todas as transações
        todas_transacoes = transacoes_agosto + transacoes_setembro + transacoes_outubro
        
        for transacao in todas_transacoes:
            db.session.add(transacao)
        
        db.session.commit()
        
        print(f"✓ {len(todas_transacoes)} transações inseridas com sucesso!")
        print("\nResumo:")
        print(f"  - Agosto 2023: {len(transacoes_agosto)} transações")
        print(f"  - Setembro 2023: {len(transacoes_setembro)} transações")
        print(f"  - Outubro 2023: {len(transacoes_outubro)} transações")
        print("\nSaldos calculados:")
        
        # Importa função de cálculo
        from utils.calculations import calcular_resumo_mensal
        
        for mes in ['2023-08', '2023-09', '2023-10']:
            resumo = calcular_resumo_mensal(mes)
            print(f"  - {mes}: Saldo Final = {resumo['saldo_final']}")


if __name__ == '__main__':
    seed_database()
