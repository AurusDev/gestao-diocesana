# Gestão Diocesana - Sistema de Gestão Financeira para Diocese

Sistema completo de gestão financeira offline para diocese, desenvolvido em Flask com banco de dados SQLite local.

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.8%2B-blue.svg)
![Flask](https://img.shields.io/badge/flask-3.0-green.svg)

## 📋 Descrição

O **Gestão Diocesana** é um aplicativo desktop offline para controle financeiro paroquial, permitindo:

- ✅ Registro de movimentações financeiras (Arrecadação, Doação, Saídas)
- ✅ Cálculo automático de saldos mensais
- ✅ Transferência automática de saldo entre meses
- ✅ Exportação de relatórios em PDF
- ✅ Interface intuitiva baseada em dashboard
- ✅ Banco de dados local (SQLite) - 100% offline

## 🛠️ Tecnologias Utilizadas

### Backend
- **Flask 3.0** - Framework web Python
- **SQLAlchemy** - ORM para banco de dados
- **Flask-Migrate** - Gerenciamento de migrações
- **SQLite** - Banco de dados local

### Frontend
- **Jinja2** - Template engine
- **Bootstrap 5.3** - Framework CSS
- **Bootstrap Icons** - Ícones
- **JavaScript Vanilla** - Interatividade

### Exportação
- **WeasyPrint** - Geração de PDF

## 📁 Estrutura do Projeto

```
gestao-diocesana/
│
├── app.py                      # Aplicação Flask principal
├── config.py                   # Configurações da aplicação
├── models.py                   # Modelos de dados (SQLAlchemy)
├── routes.py                   # Rotas e controladores
├── seed.py                     # Script para popular dados exemplo
├── requirements.txt            # Dependências Python
├── .env.example                # Exemplo de variáveis de ambiente
│
├── templates/                  # Templates Jinja2
│   ├── base.html              # Template base
│   ├── dashboard.html         # Dashboard mensal
│   ├── pdf_report.html        # Template PDF
│   └── components/
│       └── transaction_modal.html  # Modal novo lançamento
│
├── static/                     # Arquivos estáticos
│   ├── css/
│   │   └── styles.css         # Estilos customizados
│   └── js/
│       ├── main.js            # JavaScript principal
│       └── date-pickers.js    # Pickers de data
│
├── utils/                      # Utilitários
│   ├── __init__.py
│   ├── calculations.py        # Cálculos financeiros
│   └── pdf_generator.py       # Gerador de PDF
│
├── migrations/                 # Migrações do banco de dados
└── gestao_diocesana.db        # Banco SQLite (criado após setup)
```

## 🚀 Instalação e Configuração

### Pré-requisitos

- Python 3.8 ou superior
- pip (gerenciador de pacotes Python)
- Ambiente virtual (recomendado)

### Passo a Passo

#### 1. Clonar ou baixar o projeto

```bash
cd caminho/para/gestao-diocesana
```

#### 2. Criar ambiente virtual

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

#### 3. Instalar dependências

```bash
pip install -r requirements.txt
```

> **Nota**: No Windows, a instalação do WeasyPrint pode requerer o GTK3 runtime. Se encontrar erros, siga as [instruções oficiais](https://doc.courtbouillon.org/weasyprint/stable/first_steps.html#installation).

#### 4. Configurar variáveis de ambiente (opcional)

```bash
# Copiar arquivo exemplo
copy .env.example .env

# Editar .env e configurar SECRET_KEY
```

#### 5. Inicializar banco de dados

```bash
# Criar banco de dados
flask db init
flask db migrate -m "Initial migration"
flask db upgrade
```

Ou simplesmente executar o app (ele cria as tabelas automaticamente):

```bash
python app.py
```

#### 6. Popular com dados exemplo (opcional)

```bash
python seed.py
```

Isso criará transações exemplo para os meses de Agosto, Setembro e Outubro de 2023.

#### 7. Executar a aplicação

```bash
# Método 1: Usando Flask CLI
flask run

# Método 2: Executando diretamente
python app.py
```

A aplicação estará disponível em: **http://127.0.0.1:5000**

## 📖 Uso

### Dashboard Mensal

- Acesse a URL raiz (`/`) para ser redirecionado ao mês atual
- Use a **sidebar lateral** para navegar entre meses
- Visualize 4 cards de resumo:
  - **Saldo Inicial**: Saldo final do mês anterior
  - **Total Entradas**: Soma de Arrecadação + Doação
  - **Total Saídas**: Soma de todas as despesas
  - **Saldo Final**: Saldo Inicial + Entradas - Saídas

### Criar Novo Lançamento

1. Clique no botão **"Novo Lançamento"**
2. Preencha o formulário:
   - **Descrição**: Ex: "Ofertas da Missa de Domingo"
   - **Tipo**: Arrecadação, Doação ou Saída
   - **Valor**: Em reais (ex: 1.234,56)
   - **Data do Lançamento**: Data real da transação
   - **Mês de Competência**: Mês ao qual pertence a transação
   - **Categoria**: Apenas para saídas (ex: Infraestrutura, Utilidades)
3. Clique em **"Salvar Lançamento"**

### Buscar Lançamentos

- Use a barra de busca no topo do dashboard
- Pesquise por descrição de transação

### Exportar Relatório PDF

- Clique no botão **"Exportar Relatório PDF"**
- O PDF será gerado e baixado automaticamente com:
  - Resumo financeiro do mês
  - Todas as transações (Entradas e Saídas)
  - Totais e saldo final

## 💡 Regras de Negócio

### Cálculos Mensais

Para cada mês:

1. **Subtotal Arrecadação** = Soma de todas transações tipo `ARRECADACAO`
2. **Subtotal Doação** = Soma de todas transações tipo `DOACAO`
3. **Total Entradas** = Subtotal Arrecadação + Subtotal Doação
4. **Total Saídas** = Soma de todas transações tipo `SAIDA`
5. **Saldo Inicial** = Saldo Final do mês anterior (ou R$ 0,00 se não houver)
6. **Saldo Final** = Saldo Inicial + Total Entradas - Total Saídas

### Validações

- ✅ Valor da transação deve ser **maior que zero**
- ✅ Campos obrigatórios: Descrição, Tipo, Valor, Data, Mês de Competência
- ✅ Categoria é **obrigatória apenas para Saídas**
- ✅ Valores armazenados em **centavos** para evitar erros de arredondamento

### Transferência de Saldo

O saldo final de cada mês é **automaticamente transferido** como saldo inicial do mês seguinte. Não há necessidade de configuração manual.

## 🔧 Troubleshooting

### Erro ao instalar WeasyPrint (Windows)

**Problema**: `OSError: cannot load library 'gobject-2.0-0'`

**Solução**: Instale o GTK3 Runtime:
1. Baixe em: https://github.com/tschoonj/GTK-for-Windows-Runtime-Environment-Installer/releases
2. Execute o instalador
3. Reinicie o terminal e tente novamente

### Banco de dados vazio

Se o banco está vazio após a configuração:

```bash
python seed.py
```

### Porta 5000 já está em uso

Altere a porta em `app.py`:

```python
app.run(debug=True, host='127.0.0.1', port=5001)
```

### Templates não encontrados

Certifique-se de que a estrutura de pastas está correta e que você está executando `python app.py` do diretório raiz do projeto.

## 🎯 Funcionalidades Futuras

- [ ] Edição de transações existentes
- [ ] Exclusão de transações com confirmação
- [ ] Filtros avançados (por categoria, tipo, período)
- [ ] Gráficos de evolução financeira
- [ ] Backup automático do banco de dados
- [ ] Importação de dados CSV/Excel
- [ ] Múltiplos exercícios fiscais (anos)
- [ ] Relatórios comparativos entre meses
- [ ] Autenticação e controle de acesso

## 📄 Licença

Este projeto está sob a licença MIT. Consulte o arquivo LICENSE para mais detalhes.

## 👥 Suporte

Para dúvidas ou problemas:
- Abra uma issue no repositório
- Consulte a documentação do Flask: https://flask.palletsprojects.com/
- Documentação do SQLAlchemy: https://docs.sqlalchemy.org/

---

**Desenvolvido com ❤️ para gestão financeira paroquial eficiente**
