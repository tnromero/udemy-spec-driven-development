# Dashboard de Concessionárias

Painel somente leitura sobre o banco de dados PostgreSQL de uma rede de concessionárias, construído em Python + Streamlit. Projeto utilizando técnicas de Spec-Driven Development (SDD) com Claude Code.

## Estrutura

Regras estão em `AGENTS.md`, specs em `specs/<pasta>`(requirements.md, desing.md, tasks.md), diagrama em `docs/`, prompt prontos em `prompts.md`.

## Como Implementar

Abra o LLM na raiz desta pasta e use os prompts de `prompts.md`, um por spec, na ordem númerica.

## Executar os dashboards

Ative o ambiente virtual, instale as dependências de `requirements.txt` e
inicie a aplicação uma vez:

```bash
python -m streamlit run app.py
```

Use a navegação lateral do Streamlit para alternar entre Dashboard Executivo e
Análise Comercial.

Configure as variáveis `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER` e
`DB_PASSWORD` no ambiente ou em `st.secrets` antes de iniciar o app.
