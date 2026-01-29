"""
Aplicação Flask - Gestão Diocesana
Sistema de gestão financeira para diocese
"""
import os
from flask import Flask
from flask_migrate import Migrate
from models import db
from routes import main_bp
from config import config


def create_app(config_name='default'):
    """Factory de criação da aplicação Flask"""
    
    app = Flask(__name__)
    
    # Carregar configurações
    app.config.from_object(config[config_name])
    
    # Inicializar extensões
    db.init_app(app)
    migrate = Migrate(app, db)
    
    # Registrar blueprints
    app.register_blueprint(main_bp)
    
    # Criar tabelas (se não existirem)
    with app.app_context():
        db.create_all()
    
    return app


if __name__ == '__main__':
    # Determina ambiente
    env = os.environ.get('FLASK_ENV', 'development')
    
    # Cria aplicação
    app = create_app(env)
    
    # Executa servidor
    app.run(debug=(env == 'development'), host='127.0.0.1', port=5000)
