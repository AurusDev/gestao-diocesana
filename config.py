"""
Configurações da aplicação Gestão Diocesana
"""
import os
from pathlib import Path

# Diretório base do projeto
BASE_DIR = Path(__file__).resolve().parent


class Config:
    """Configuração base da aplicação"""
    
    # Chave secreta para sessões e CSRF
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    
    # Configuração do banco de dados SQLite
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        f'sqlite:///{BASE_DIR / "gestao_diocesana.db"}'
    
    # Desabilita track modifications para performance
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Configurações de paginação
    TRANSACTIONS_PER_PAGE = 50
    
    # Timezone
    TIMEZONE = 'America/Sao_Paulo'


class DevelopmentConfig(Config):
    """Configuração para ambiente de desenvolvimento"""
    DEBUG = True
    TESTING = False


class ProductionConfig(Config):
    """Configuração para ambiente de produção"""
    DEBUG = False
    TESTING = False


# Mapeia os ambientes
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
