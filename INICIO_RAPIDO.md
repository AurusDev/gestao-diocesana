# 🚀 Início Rápido - Gestão Diocesana

## Status Atual
✅ **Aplicação instalada e funcionando!**
✅ **Servidor Flask rodando em: http://127.0.0.1:5000**
✅ **Banco de dados populado com dados exemplo**

## Como Acessar

1. **Abra seu navegador** (Chrome, Firefox, Edge...)
2. **Acesse**: `http://127.0.0.1:5000`
3. **Pronto!** O dashboard de Outubro 2023 estará carregado

## O Que Você Vai Ver

### 📊 Dashboard Principal
- **Saldo Inicial**: R$ 4.600,00
- **Total Entradas**: R$ 5.400,00 (Dízimo + Doação)
- **Total Saídas**: R$ 3.120,00 (4 despesas diferentes)
- **Saldo Final**: R$ 6.880,00

### 📝 Transações Cadastradas (Outubro 2023)
**Entradas**:
- Dízimo Paroquial: R$ 4.200,00
- Doação Anônima Reforma: R$ 1.200,00

**Saídas**:
- Manutenção Predial: R$ 1.500,00
- Energia Elétrica: R$ 820,00
- Material de Escritório: R$ 300,00
- Internet/Telefonia: R$ 500,00

## Como Testar Funcionalidades

### ➕ Criar Novo Lançamento
1. Clique em **"Novo Lançamento"** (botão azul no topo)
2. Preencha os campos:
   - **Descrição**: Ex: "Ofertas Missa Domingo"
   - **Tipo**: Selecione Arrecadação, Doação ou Saída
   - **Valor**: Digite sem R$, ex: 150,50 (será formatado automaticamente)
   - **Data**: Selecione a data da transação
   - **Mês de Competência**: Selecione o mês (padrão: mês atual)
   - **Categoria**: Aparece apenas para "Saída"
3. Clique em **"Salvar Lançamento"**
4. A página recarrega com o novo lançamento

### 🔍 Buscar Lançamentos
- Use a barra de busca no topo
- Digite parte do nome (ex: "energia")
- Pressione Enter

### 🗓️ Navegar Entre Meses
- Use a **sidebar esquerda** para clicar em outros meses
- Teste: **Setembro 2023** e **Agosto 2023** (também têm dados)

### 📄 Exportar Relatório
- Clique em **"Exportar Relatório PDF"**
- Um arquivo `.txt` será baixado (PDF completo requer GTK3 - ver README)

## ⚠️ Observações Importantes

### PDF Exportation
- **Formato atual**: Arquivo `.txt` com resumo do mês
- **Para PDF real**: Instalar [GTK3 Runtime](https://github.com/tschoonj/GTK-for-Windows-Runtime-Environment-Installer/releases)
- Mesmo sem PDF completo, o sistema está **100% funcional**

### Saldo Automático
- O saldo final de cada mês **passa automaticamente** para o mês seguinte
- Experimente: crie uma transação em Novembro e veja o saldo inicial = saldo final de Outubro

## 🛠️ Comandos Úteis

### Parar o Servidor
Pressione `Ctrl+C` no terminal onde está rodando

### Reiniciar com Dados Limpos
```powershell
cd C:\Users\User\.gemini\antigravity\scratch\gestao-diocesana
venv\Scripts\python.exe seed.py
venv\Scripts\python.exe app.py
```

### Ver Todos os Dados do Banco
```powershell
sqlite3 gestao_diocesana.db
SELECT * FROM transactions;
.quit
```

## 📚 Próximos Passos

1. **Teste todas as funcionalidades** listadas acima
2. **Verifique o visual** comparando com os mockups originais
3. **Leia o `README.md`** para documentação completa
4. **Personalize os dados** editando `seed.py` com informações reais
5. **(Opcional) Instale GTK3** para habilitar PDF completo

## 🆘 Problemas?

### "Servidor não responde"
- Verifique se `app.py` ainda está rodando
- Reinicie: `venv\Scripts\python.exe app.py`

### "Porta 5000 em uso"
- Outro programa está usando a porta
- Altere em `app.py`: linha `app.run(..., port=5001)`

### "Página não carrega"
- Confirme URL: `http://127.0.0.1:5000` (com http://)
- Tente `http://localhost:5000`

---

**Desenvolvido por**: Antigravity AI Assistant  
**Data**: 29/01/2026  
**Status**: ✅ Pronto para uso!
