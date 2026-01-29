"""
Modelos de dados do sistema Gestão Diocesana
"""
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import CheckConstraint

db = SQLAlchemy()


class Transaction(db.Model):
    """
    Modelo de Transação Financeira
    
    Armazena todas as movimentações financeiras (entradas e saídas)
    com valores em centavos para evitar problemas de arredondamento.
    """
    __tablename__ = 'transactions'
    
    # Campos principais
    id = db.Column(db.Integer, primary_key=True)
    data_lancamento = db.Column(db.Date, nullable=False, index=True)
    mes_competencia = db.Column(db.String(7), nullable=False, index=True)  # Formato: YYYY-MM
    descricao = db.Column(db.String(255), nullable=False)
    tipo = db.Column(db.Enum('ARRECADACAO', 'DOACAO', 'SAIDA', name='tipo_enum'), nullable=False)
    categoria = db.Column(db.String(100), nullable=True)  # Obrigatório apenas para SAIDA
    valor_centavos = db.Column(db.Integer, nullable=False)  # Valor em centavos
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Constraints
    __table_args__ = (
        CheckConstraint('valor_centavos > 0', name='check_valor_positivo'),
        CheckConstraint(
            "(tipo != 'SAIDA') OR (categoria IS NOT NULL AND categoria != '')",
            name='check_categoria_saida'
        ),
    )
    
    def __repr__(self):
        return f'<Transaction {self.id}: {self.descricao} - R$ {self.valor_centavos/100:.2f}>'
    
    def to_dict(self):
        """Converte a transação para dicionário"""
        return {
            'id': self.id,
            'data_lancamento': self.data_lancamento.isoformat(),
            'mes_competencia': self.mes_competencia,
            'descricao': self.descricao,
            'tipo': self.tipo,
            'categoria': self.categoria,
            'valor_centavos': self.valor_centavos,
            'valor_reais': self.valor_centavos / 100,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    @property
    def valor_reais(self):
        """Retorna o valor em reais (float)"""
        return self.valor_centavos / 100
    
    @staticmethod
    def from_dict(data):
        """Cria uma transação a partir de um dicionário"""
        return Transaction(
            data_lancamento=data.get('data_lancamento'),
            mes_competencia=data.get('mes_competencia'),
            descricao=data.get('descricao'),
            tipo=data.get('tipo'),
            categoria=data.get('categoria'),
            valor_centavos=data.get('valor_centavos')
        )
