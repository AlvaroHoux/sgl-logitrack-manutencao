# SGL — Sistema de Gestão Logística (Refatorado e Evoluído)

Projeto desenvolvido para a disciplina **Manutenção e Evolução de Software** (Engenharia de Software — Profª Vanessa Marques Alves da Silva Lima), aplicando governança IEEE 14764 / ITIL 4, engenharia reversa, princípios SOLID, conformidade LGPD e cobertura automatizada de testes sobre a base legada [`sgl_legado.py`](sgl_legado.py).

## Estrutura do Projeto

- [`sgl_legado.py`](sgl_legado.py): código monolítico original preservado como linha de base ("Antes").
- [`sgl/`](sgl/): pacote refatorado e evoluído (`excecoes.py`, `lgpd.py`, `modelos.py`, `fretes.py`, `calculadoras.py`, `repositorios.py`, `infraestrutura.py`, `relatorios.py`, `servicos.py`).
- [`tests/`](tests/): suíte de testes unitários e de integração com `pytest` (17 testes, 99.76% de cobertura).
- [`main.py`](main.py): demonstração executável dos fluxos implementados.
- [`DOCUMENTACAO.md`](DOCUMENTACAO.md): entrega completa das Etapas 1 a 4 (Governança, Engenharia Reversa, Refatoração, Métricas Antes vs. Depois e Strangler Fig Pattern).
- [`.flake8`](.flake8) e [`pyproject.toml`](pyproject.toml): configuração de linter e cobertura.

## Como Executar

```bash
# Executar demonstração completa
.venv/bin/python main.py

# Executar suíte de testes com relatório de cobertura
.venv/bin/pytest --cov=sgl --cov-report=term-missing

# Verificar qualidade e estilo de código (linter)
.venv/bin/flake8 sgl tests main.py

# Medir complexidade ciclomática e índice de manutenibilidade
.venv/bin/radon cc -s -a sgl/
.venv/bin/radon mi -s sgl/
```
