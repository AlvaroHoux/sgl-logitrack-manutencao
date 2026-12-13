# Documentação Técnica — Manutenção e Evolução do SGL (LogiTrack Brasil)

- **Curso:** Engenharia de Software
- **Disciplina:** Manutenção e Evolução de Software
- **Aluno:** Álvaro Victor da Silva Souza
- **Docente:** Vanessa Marques Alves da Silva Lima
- **Sistema:** SGL — Sistema de Gestão Logística (`sgl_legado.py` $\rightarrow$ pacote `sgl/`)

---

## Etapa 1 — Governança, Suporte e Processo (IEEE Std. 14764-2006 & ITIL 4)

### 1.1 Plano de Manutenção da Squad

Para sustentar a operação contínua da LogiTrack Brasil enquanto o monólito legado é estabilizado e evoluído, a Squad de Manutenção adota um modelo híbrido **Scrumban** (cadência Scrum com controle de fluxo Kanban):

1. **Fluxo Kanban / Scrumban e Limites de WIP:**
   - Colunas do quadro: `Backlog / Triagem` $\rightarrow$ `Pronto para Desenvolvimento` $\rightarrow$ `Em Desenvolvimento (WIP <= 3)` $\rightarrow$ `Code Review & QA (WIP <= 2)` $\rightarrow$ `Homologação / Staging` $\rightarrow$ `Concluído`.
   - **Sprints curtas de 1 semana** para entregas adaptativas e perfectivas (Tickets `#4` a `#8`), reservando **30% da capacidade** da sprint como faixa expressa (*swimlane* de emergência) para incidentes corretivos imediatos (`P1`/`P2`, como `#1` e `#2`).
   - Revisão de métricas semanal (*Lead Time*, *Cycle Time*, taxa de reabertura de incidentes).

2. **Gestão de Débito Técnico:**
   - **Regra do Escoteiro (*Boy Scout Rule*):** todo chamado alterado em módulo legado deve incluir cobertura de testes automatizados para o trecho modificado e remoção de código morto adjacente.
   - **Registro e Priorização (Fowler Technical Debt Quadrant):** cada débito técnico identificado recebe um ticket próprio (ex.: `#4` e `#8`) pontuado por *Custo de Atraso* vs. *Esforço*, garantindo alocação mínima de **20% de cada Sprint** para redução estrutural de acoplamento e complexidade ciclomática.
   - **Critério de Saída (DoD — Definition of Done):** código revisado por pares, cobertura $\ge 70\%$ no módulo afetado, zero violações no linter (`flake8`) e testes de regressão verdes.

3. **Padrões de Código e Qualidade:**
   - Estilo **PEP 8** verificado automaticamente via `flake8` (limite de 100 caracteres por linha, configurado em `.flake8`).
   - Tipagem estática explícita (*Type Hints* PEP 484) e *docstrings* em todas as classes, funções e métodos públicos.
   - Complexidade ciclomática máxima alvo $\le 10$ por bloco (nota `A` ou `B` no `radon cc`), idealmente $\le 5$ (nota `A`).
   - Conformidade obrigatória com a **LGPD** (mascaramento de CPF e e-mail em logs e relatórios).

4. **Estratégia de Branches no Git (GitFlow Simplificado):**
   - `main`: código estável em produção (protegida; exige PR aprovado + CI verde; gera tags semânticas `vX.Y.Z`).
   - `develop`: integração contínua da sprint em curso.
   - `feature/ticket-<id>-<descricao>`: evoluções, refatorações e melhorias (derivadas de `develop`).
   - `fix/ticket-<id>-<descricao>`: correções não emergenciais (derivadas de `develop`).
   - `hotfix/ticket-<id>-<descricao>`: incidentes críticos em produção (`P1`), derivados diretamente da `main` com *merge* obrigatório de volta em `main` e `develop`.
   - Convenção de commits (*Conventional Commits*): `fix(status): bloqueia cancelamento pós-entrega (#101)`, `feat(frete): adiciona modalidade DRONE_URBANO (#105)`, `refactor(sgl): aplica SOLID e remove codigo morto (#104 #108)`.

---

### 1.2 Governança ITIL 4 — Matriz de Criticidade, SLAs, SLOs e SLIs

#### Matriz Impacto x Urgência

| Impacto \ Urgência | Alta (Parada / Prejuízo Imediato) | Média (Degradação Parcial) | Baixa (Solicitação Planejável) |
| :--- | :---: | :---: | :---: |
| **Alto (Afeta faturamento, compliance ou toda a operação)** | **P1 — Crítica** | **P2 — Alta** | **P3 — Média** |
| **Médio (Afeta um módulo ou grupo de clientes)** | **P2 — Alta** | **P3 — Média** | **P4 — Baixa** |
| **Baixo (Cosmético, melhoria interna ou débito técnico)** | **P3 — Média** | **P4 — Baixa** | **P4 — Baixa** |

#### Tabela de SLAs, SLOs e SLIs por Criticidade

| Prioridade | Descrição / Exemplos | SLA — Tempo de Resposta (Triagem) | SLA — Tempo de Resolução | SLO (Meta de Confiabilidade) | SLI (Indicador Medido) |
| :---: | :--- | :---: | :---: | :--- | :--- |
| **P1 (Crítica)** | Erro financeiro em produção, vazamento LGPD ativo, parada total (ex.: `#1`, `#3`) | $\le 15$ min | $\le 4$ horas | $99{,}5\%$ dos incidentes P1 resolvidos dentro do SLA; disponibilidade $\ge 99{,}9\%$ | `% de incidentes P1 encerrados <= 4h`; taxa de erros HTTP/serviço `5xx` |
| **P2 (Alta)** | Falha de regra de negócio com impacto financeiro limitado ou risco de ambiente (ex.: `#2`, `#7`) | $\le 1$ hora | $\le 24$ horas (1 dia útil) | $95\%$ dos chamados P2 resolvidos dentro do SLA | `% de chamados P2 resolvidos <= 24h`; latência p95 de cotações `< 200 ms` |
| **P3 (Média)** | Novas modalidades ou integrações planejadas (ex.: `#5`, `#6`) | $\le 4$ horas | $\le 5$ dias úteis (1 Sprint) | $90\%$ entregues dentro da sprint planejada | *Lead time* médio de entrega; cobertura de testes $\ge 70\%$ |
| **P4 (Baixa)** | Refatoração estrutural, limpeza de código e débito técnico (ex.: `#4`, `#8`) | $\le 1$ dia útil | $\le 2$ Sprints | $100\%$ das PRs com `flake8` zerado e CC média $\le 5$ | Índice de Manutenibilidade (`radon mi`) $\ge 40$; violações de linter $= 0$ |

#### Ciclo de Vida de Chamados e Escalonamento (L1 / L2 / L3)

```mermaid
flowchart TD
    A["1. Registro do Chamado (Service Desk / Portal)"] --> B["2. Triagem Automática e Manual (Impacto x Urgência)"]
    B --> C{"Nível 1 (L1) - Suporte Operacional<br/>Dúvidas, reprocessamento, status"}
    C -- "Resolvido em L1" --> G["6. Validação com Usuário e Encerramento"]
    C -- "Erro de regra, dado ou integração" --> D{"Nível 2 (L2) - Sustentação / AppOps<br/>Análise de logs, reprodução, contorno"}
    D -- "Resolvido em L2" --> G
    D -- "Bug no código, arquitetura ou segurança" --> E["Nível 3 (L3) - Squad de Engenharia<br/>Hotfix / Feature / Refatoração + Testes"]
    E --> F["5. Code Review, CI (pytest + flake8) e Deploy"]
    F --> G
    G --> H["7. Registro na Base de Conhecimento / Lições Aprendidas"]
```

- **L1 (Service Desk):** registro inicial, categorização ITIL, verificação de parâmetros de entrada e resolução de dúvidas operacionais.
- **L2 (Sustentação / SRE):** análise de logs mascarados, consulta a banco SQLite/JSON, aplicação de *workarounds* documentados e escalonamento técnico.
- **L3 (Squad de Manutenção & Evolução):** diagnóstico em código-fonte, correção de defeitos, evolução arquitetural, criação de testes automatizados e *deploy*.

---

### 1.3 Triagem dos 8 Tickets segundo a Norma ISO/IEC/IEEE 14764-2006

A norma **ISO/IEC/IEEE 14764** classifica a manutenção em quatro categorias principais: **Corretiva** (subdividida operacionalmente em *Imediata/Emergencial* e *Adiada/Programada*), **Adaptativa**, **Perfectiva** e **Preventiva**.

| Ticket (Ref. Execução) | Descrição Resumida | Classificação IEEE 14764 | Prioridade | Justificativa Técnica | Esforço Estimado |
| :--- | :--- | :--- | :---: | :--- | :---: |
| **#1 (`#101`)** | Bloquear transição `ENTREGUE -> CANCELADO` e abater `total_faturado` em cancelamentos válidos | **Corretiva Imediata** | **P1** | Defeito crítico em produção com impacto direto no faturamento financeiro e integridade de estado; exige correção emergencial (*hotfix*). | **3 pts** (~4h) |
| **#2 (`#102`)** | Garantir piso mínimo operacional de R$ 50,00 após desconto VIP | **Corretiva Adiada** | **P2** | Falha de lógica de negócio pré-existente que gera prejuízo em entregas curtas de clientes VIP, contornável temporariamente até a entrega da sprint. | **2 pts** (~3h) |
| **#3 (`#103`)** | Mascarar CPF e e-mail em logs e relatórios financeiros (LGPD) | **Adaptativa** *(Compliance Legal)* | **P1** | Adequação obrigatória do software a mudança/exigência externa regulatória (Lei Geral de Proteção de Dados e auditoria jurídica). | **3 pts** (~4h) |
| **#4 (`#104`)** | Decompor `SistemaGestaoLogistica` com SOLID (SRP, OCP, DIP) e suíte de testes ($\ge 70\%$) | **Preventiva** | **P4** | Reestruturação interna para detectar e corrigir erosão arquitetural latente, reduzindo complexidade e criando rede de segurança contra futuras regressões. | **8 pts** (~12h) |
| **#5 (`#105`)** | Adicionar modalidade `DRONE_URBANO` ($\le 15$ kg, $\le 30$ km, R$ 45 + R$ 1,80/km) | **Perfectiva** *(Evolutiva)* | **P3** | Nova funcionalidade solicitada pela diretoria comercial para expandir o portfólio de serviços e receitas do sistema. | **3 pts** (~4h) |
| **#6 (`#106`)** | Retornar prazo estimado em dias úteis e JSON padronizado em `simular_cotacao_rapida` | **Adaptativa** *(Integração)* | **P3** | Adaptação do contrato de saída para atender ao novo portal web de clientes (mudança na interface com sistema externo). | **2 pts** (~3h) |
| **#7 (`#107`)** | Substituir `DB_ENTREGAS` em memória por SQLite/JSON via padrão Repository | **Adaptativa** *(Ambiente/Infra)* | **P2** | Adaptação técnica para suportar o novo ambiente de execução em contêineres Linux na nuvem, mantendo as regras de negócio intactas. | **5 pts** (~6h) |
| **#8 (`#108`)** | Remover `calcular_rota_antiga_v1`, eliminar duplicação (DRY) e configurar `flake8` | **Preventiva** | **P4** | Eliminação proativa de *Dead Code*, *Duplicated Code* e ausência de análise estática para aumentar manutenibilidade futura. | **3 pts** (~4h) |

> **Total de esforço estimado da Squad:** 29 Story Points (~40 horas de engenharia).

---

## Etapa 2 — Engenharia Reversa e Compreensão de Programas

### 2.1 Análise Estática Inicial (`sgl_legado.py`)

Ferramentas executadas diretamente sobre o arquivo original `sgl_legado.py` (mantido intacto como linha de base):

1. **Complexidade Ciclomática (`radon cc -s -a sgl_legado.py`):**

| Bloco / Método | Tipo | CC | Classificação Radon | Diagnóstico |
| :--- | :---: | :---: | :---: | :--- |
| `SistemaGestaoLogistica.processar_pedido_entrega` | Método | **16** | **C** (Risco moderado/alto) | *Long Method* com 18 parâmetros, frete + imposto + seguro + desconto + log + e-mail acoplados |
| `SistemaGestaoLogistica.simular_cotacao_rapida` | Método | **12** | **C** (Risco moderado) | Lógica de frete e imposto duplicada integralmente |
| `SistemaGestaoLogistica` | Classe | **7** | **B** | *God Class* acumulando todas as responsabilidades |
| `SistemaGestaoLogistica.atualizar_status_entrega` | Método | **3** | **A** | Sem validação de máquina de estados |
| `calcular_rota_antiga_v1` | Função | **2** | **A** | *Dead Code* sem chamadores |
| `SistemaGestaoLogistica.gerar_relatorio_financeiro_texto` | Método | **2** | **A** | Expõe CPF em texto puro |
| `SistemaGestaoLogistica.__init__` | Método | **1** | **A** | Estado em memória acoplado a listas globais |
| `SistemaGestaoLogistica.exportar_dados_json` | Método | **1** | **A** | Expõe CPF e e-mail em texto puro |
| **Média Geral (8 blocos)** | — | **5.50** | **B** | Elevada concentração de complexidade em 2 métodos |

2. **Índice de Manutenibilidade (`radon mi -s sgl_legado.py`):** `43.36` (nota A limítrofe, puxada para baixo pelo tamanho e complexidade Halstead de `processar_pedido_entrega`).
3. **Métricas Brutas (`radon raw -s sgl_legado.py`):** `LOC: 192` | `LLOC: 113` | `SLOC: 157` | `Comments: 10` | `Blank: 23`.
4. **Linter (`flake8 --max-line-length=100 sgl_legado.py`):** 2 violações (`E501` linha 129 com 103 > 100 caracteres; `W292` ausência de nova linha ao fim do arquivo).

#### Catálogo de Code Smells Identificados

- **God Class (`sgl_legado.py:10-185`):** `SistemaGestaoLogistica` concentra validação, frete, imposto, seguro, desconto, persistência, logging, notificação e relatórios.
- **Long Method & Long Parameter List (`sgl_legado.py:19-126`):** `processar_pedido_entrega` possui **107 linhas** e **18 parâmetros** posicionais/nomeados.
- **Data Clumps (`sgl_legado.py:22-38`):** grupos recorrentes de dados trafegam soltos (`nome_cliente`, `cpf_cliente`, `email_cliente`; `rua_*`, `cidade_*`, `estado_*`, `cep_*`; `peso_kg`, `distancia_km`, `tipo_carga`, `valor_declarado`).
- **Switch/If-Else Gigante — Violação de OCP (`sgl_legado.py:49-67` e `134-149`):** cadeias `if/elif` por string de `modalidade`.
- **Duplicated Code — Violação de DRY (`sgl_legado.py:48-77` vs. `133-158`):** fórmulas de frete e alíquotas estaduais copiadas entre `processar_pedido_entrega` e `simular_cotacao_rapida`.
- **Estado Global Compartilhado (`sgl_legado.py:5-7`):** `DB_ENTREGAS`, `LOGS_SISTEMA` e `TAXA_BASE_SEGURO` em escopo de módulo.
- **Dead Code (`sgl_legado.py:188-192`):** função `calcular_rota_antiga_v1` sem uso no sistema.
- **Violação de LGPD (`sgl_legado.py:43, 65, 121-122, 168, 177, 184`):** CPF e e-mail em texto puro em logs e relatórios.

---

### 2.2 Diagramas da Arquitetura Atual (Engenharia Reversa — Mermaid.js)

#### Diagrama de Componentes / Arquitetura Atual

```mermaid
flowchart LR
    CLI["Chamador / Scripts"] --> MONO["Monólito sgl_legado.py<br/>(SistemaGestaoLogistica)"]
    subgraph MONO_INT["Acoplamento Interno (God Class)"]
        direction TB
        M1["Regras de Frete, Imposto, Seguro e Desconto"]
        M2["Controle de Status e Faturamento"]
        M3["Formatação de Relatório Texto e JSON"]
        M4["Notificação via stdout (print)"]
    end
    MONO --- MONO_INT
    MONO --> GLOB1[("DB_ENTREGAS<br/>(Lista Global em RAM)")]
    MONO --> GLOB2[("LOGS_SISTEMA<br/>(Lista Global em RAM)")]
    DEAD["calcular_rota_antiga_v1()<br/>(Código Morto)"] -. "Sem referências" .- MONO
```

#### Diagrama de Sequência — `processar_pedido_entrega` (Atual)

```mermaid
sequenceDiagram
    actor Operador
    participant SGL as SistemaGestaoLogistica
    participant DB as DB_ENTREGAS (Global)
    participant LOG as LOGS_SISTEMA (Global)
    participant STDOUT as Console (print)

    Operador->>SGL: processar_pedido_entrega(18 parâmetros)
    alt peso_kg <= 0 ou distancia_km <= 0
        SGL->>LOG: append("[ERRO] CPF em texto puro")
        SGL-->>Operador: {"status": "erro", ...}
    else Dados válidos
        SGL->>SGL: Calcula frete (if/elif modalidade)
        alt Modalidade desconhecida
            SGL->>LOG: append("[ERRO] CPF em texto puro")
            SGL-->>Operador: {"status": "erro", ...}
        else Modalidade válida
            SGL->>SGL: Calcula imposto (if/else estados)
            SGL->>SGL: Calcula seguro (TAXA_BASE_SEGURO * tipo)
            SGL->>SGL: Calcula desconto VIP (BUG: sem piso R$ 50,00)
            SGL->>DB: append(registro dict)
            SGL->>SGL: total_faturado += total_final
            SGL->>LOG: append("[INFO] nome, CPF e e-mail em texto puro")
            SGL->>STDOUT: print("Enviando e-mail...")
            SGL-->>Operador: retorna registro dict
        end
    end
```

#### Diagrama de Classes Atual

```mermaid
classDiagram
    class ModuloGlobal {
        +list DB_ENTREGAS
        +list LOGS_SISTEMA
        +float TAXA_BASE_SEGURO = 0.025
        +calcular_rota_antiga_v1(x, y, z)
    }

    class SistemaGestaoLogistica {
        +float total_faturado
        +int erros
        +processar_pedido_entrega(18 params) dict
        +simular_cotacao_rapida(peso, dist, orig, dest, mod) float
        +atualizar_status_entrega(id_pedido, novo_status) bool
        +gerar_relatorio_financeiro_texto() str
        +exportar_dados_json() str
    }

    SistemaGestaoLogistica ..> ModuloGlobal : lê/muta estado global
```

---

### 2.3 Regras de Negócio Extraídas — Tabelas de Decisão

#### Tabela de Decisão 1: Cálculo de Frete por Modalidade

| Condição: `modalidade` | Condição Adicional | Fórmula Base | Adicional |
| :--- | :--- | :--- | :--- |
| `RODOVIARIO_PADRAO` | `peso_kg <= 500` | `(peso_kg * 1.8) + (distancia_km * 0.95)` | `0.00` |
| `RODOVIARIO_PADRAO` | `peso_kg > 500` | `(peso_kg * 1.8) + (distancia_km * 0.95)` | `+ 120.00` |
| `EXPRESSO_AEREO` | `peso_kg <= 100` | `(peso_kg * 5.4) + (distancia_km * 2.10) + 85.0` | `0.00` |
| `EXPRESSO_AEREO` | `peso_kg > 100` | `(peso_kg * 5.4) + (distancia_km * 2.10) + 85.0` | `+ 300.00` |
| `REFRIGERADO` | `distancia_km <= 300` | `(peso_kg * 3.2) + (distancia_km * 1.65)` | `0.00` |
| `REFRIGERADO` | `distancia_km > 300` | `(peso_kg * 3.2) + (distancia_km * 1.65)` | `+ 210.00` |
| `CARGA_PERIGOSA` | Qualquer peso/distância $> 0$ | `(peso_kg * 4.5) + (distancia_km * 2.50) + 400.0` | `0.00` |
| `DRONE_URBANO` *(Ticket #5)* | `peso_kg <= 15` e `distancia_km <= 30` | `45.00 + (distancia_km * 1.80)` | Rejeita se exceder limites |
| Outra modalidade | — | Erro (`ModalidadeInvalidaError`) | — |

#### Tabela de Decisão 2: Imposto Estadual sobre o Frete

| `estado_origem == estado_destino`? | `estado_destino` em `{SP, RJ, MG, PR, SC, RS}`? | Alíquota Aplicada |
| :---: | :---: | :---: |
| **Sim** | N/A | **7%** (`valor_frete * 0.07`) |
| **Não** | **Sim** (Sul/Sudeste) | **12%** (`valor_frete * 0.12`) |
| **Não** | **Não** (Demais UF) | **18%** (`valor_frete * 0.18`) |

#### Tabela de Decisão 3: Seguro de Carga e Desconto VIP

| Regra | Condição | Cálculo |
| :--- | :--- | :--- |
| **Seguro (`tipo_carga`)** | `ELETRONICOS` | `valor_declarado * 0.025 * 1.5` (`3,75%`) |
| **Seguro (`tipo_carga`)** | `PERECIVEIS` | `valor_declarado * 0.025 * 1.3` (`3,25%`) |
| **Seguro (`tipo_carga`)** | Demais tipos | `valor_declarado * 0.025 * 1.0` (`2,50%`) |
| **Desconto (`cliente_vip`)** | `cliente_vip == False` | `0%` |
| **Desconto (`cliente_vip`)** | `cliente_vip == True` e `subtotal <= 1000` | `5%` do subtotal |
| **Desconto (`cliente_vip`)** | `cliente_vip == True` e `subtotal > 1000` | `15%` do subtotal |
| **Piso Operacional *(Ticket #2)*** | `total_final < R$ 50,00` | Ajusta `total_final = R$ 50,00` e limita o desconto a `max(0, subtotal - 50,00)` |

---

## Etapa 3 — Rede de Segurança, Refatoração e Evolução Prática

### 3.1 Eliminação de Code Smells com SOLID (Tickets `#104` e `#108`)

| Code Smell / Problema | Princípio / Padrão Aplicado | Solução Implementada no Pacote `sgl/` |
| :--- | :--- | :--- |
| **God Class** (`SistemaGestaoLogistica`) | **SRP** (Single Responsibility) | Divisão em `ServicoCotacao`, `ServicoGestaoLogistica`, `CalculadoraImposto`, `CalculadoraSeguro`, `CalculadoraDesconto`, `GeradorRelatorioFinanceiro`, `RepositorioEntregas` e `LoggerAuditoria`. |
| **Switch/If-Else gigante** de frete | **OCP** (Open/Closed) + **Strategy** | Interface `CalculadoraFrete` (`sgl/fretes.py`) com 5 estratégias concretas registradas em `RegistroModalidadesFrete`, permitindo registrar novas modalidades sem editar código existente. |
| **Alto acoplamento global** (`DB_ENTREGAS`, `LOGS_SISTEMA`) | **DIP** (Dependency Inversion) + **Repository** | `ServicoGestaoLogistica` depende apenas das abstrações `RepositorioEntregas`, `LoggerAuditoria` e `NotificadorCliente` injetadas via construtor (`sgl/servicos.py`). |
| **Long Parameter List & Data Clumps** (18 args) | **Value Objects** (`@dataclass`) | Agrupamento em `Cliente`, `Endereco` e `Carga` (`sgl/modelos.py`), reduzindo `processar_pedido` para 6 parâmetros semânticos. |
| **Duplicated Code** (frete + imposto) | **DRY** | `ServicoGestaoLogistica.processar_pedido` delega frete e imposto para `ServicoCotacao.calcular_cotacao`. |
| **Dead Code** (`calcular_rota_antiga_v1`) | Limpeza estrutural | Função obsoleta removida integralmente do código refatorado (`sgl/`). |

#### Diagrama de Classes da Nova Arquitetura (`sgl/`)

```mermaid
classDiagram
    class ServicoGestaoLogistica {
        -RepositorioEntregas _repositorio
        -ServicoCotacao _cotacao
        -CalculadoraSeguro _seguro
        -CalculadoraDesconto _desconto
        -LoggerAuditoria _logger
        -NotificadorCliente _notificador
        +processar_pedido(id_pedido, cliente, origem, destino, carga, modalidade) PedidoEntrega
        +atualizar_status_entrega(id_pedido, novo_status) PedidoEntrega
        +obter_total_faturado() float
    }

    class ServicoCotacao {
        -RegistroModalidadesFrete _modalidades
        -CalculadoraImposto _imposto
        +calcular_cotacao(...) ResultadoCotacao
        +simular_cotacao_rapida(...) str
    }

    class RegistroModalidadesFrete {
        +registrar(nome, estrategia)
        +obter(nome) CalculadoraFrete
        +listar_modalidades() list~str~
    }

    class CalculadoraFrete {
        <<abstract>>
        +calcular(peso_kg, distancia_km)* float
        +estimar_prazo_dias_uteis(distancia_km)* int
    }

    class RepositorioEntregas {
        <<abstract>>
        +salvar(pedido)*
        +buscar_por_id(id_pedido)* PedidoEntrega
        +listar_todos()* list~PedidoEntrega~
        +atualizar(pedido)* bool
    }

    class GeradorRelatorioFinanceiro {
        -RepositorioEntregas _repositorio
        +gerar_texto() str
        +exportar_json(mascarar_dados_sensiveis) str
    }

    ServicoGestaoLogistica --> ServicoCotacao
    ServicoGestaoLogistica --> RepositorioEntregas
    ServicoGestaoLogistica --> CalculadoraSeguro
    ServicoGestaoLogistica --> CalculadoraDesconto
    ServicoGestaoLogistica --> LoggerAuditoria
    ServicoGestaoLogistica --> NotificadorCliente
    ServicoCotacao --> RegistroModalidadesFrete
    ServicoCotacao --> CalculadoraImposto
    RegistroModalidadesFrete o-- CalculadoraFrete
    CalculadoraFrete <|-- FreteRodoviarioPadrao
    CalculadoraFrete <|-- FreteExpressoAereo
    CalculadoraFrete <|-- FreteRefrigerado
    CalculadoraFrete <|-- FreteCargaPerigosa
    CalculadoraFrete <|-- FreteDroneUrbano
    RepositorioEntregas <|-- RepositorioEntregasSQLite
    RepositorioEntregas <|-- RepositorioEntregasJSON
    GeradorRelatorioFinanceiro --> RepositorioEntregas
```

---

### 3.2 Execução dos Chamados (`#101` a `#108`)

- **Ticket `#101` (Ciclo de Vida e Estorno):** implementado via `StatusEntrega` e `TRANSICOES_VALIDAS` em `sgl/modelos.py`. `ENTREGUE` e `CANCELADO` são estados terminais: tentar cancelar um pedido `ENTREGUE` lança `TransicaoStatusInvalidaError`. O método `obter_total_faturado()` calcula o faturamento somando exclusivamente pedidos com `status != StatusEntrega.CANCELADO`, realizando o estorno automático quando um pedido `PENDENTE_COLETA` ou `EM_TRANSITO` é cancelado.
- **Ticket `#102` (Piso Mínimo Operacional):** `CalculadoraDesconto.calcular()` em `sgl/calculadoras.py` assegura `PISO_MINIMO_OPERACIONAL = 50.00`, limitando o desconto VIP caso o valor líquido fique abaixo de R$ 50,00.
- **Ticket `#103` (Conformidade LGPD):** `sgl/lgpd.py` implementa `mascarar_cpf` (`***.456.789-**`) e `mascarar_email` (`ma***@dominio.com`). Todos os logs em `ServicoGestaoLogistica`, o relatório textual e o export JSON em `GeradorRelatorioFinanceiro` mascaram dados sensíveis.
- **Ticket `#105` (Nova Modalidade `DRONE_URBANO`):** `FreteDroneUrbano` em `sgl/fretes.py` valida `peso_kg <= 15.0` e `distancia_km <= 30.0` (lançando `LimiteModalidadeExcedidoError` caso exceda) e aplica `45.00 + (distancia_km * 1.80)` com prazo de `1` dia útil.
- **Ticket `#106` (Cotação Rápida JSON com Prazo):** `ServicoCotacao.simular_cotacao_rapida()` retorna JSON padronizado contendo `modalidade`, `valor_frete`, `imposto`, `valor_total`, `prazo_estimado_dias_uteis` e `status` (ou `{"status": "erro", "mensagem": "..."}`).
- **Ticket `#107` (Persistência Repository):** `RepositorioEntregasSQLite` e `RepositorioEntregasJSON` em `sgl/repositorios.py` persistem pedidos em disco (e suportam `:memory:` para testes isolados), preservando estado entre reinicializações de contêineres Linux.
- **Ticket `#104` e `#108` (Qualidade, Linter e Testes):** `flake8 sgl tests main.py` configurado via `.flake8` (0 violações); `pytest --cov=sgl` executado via `pyproject.toml` com **17 testes aprovados** e **99.76% de cobertura** (420 statements, 1 linha não coberta apenas no fallback de arquivo JSON vazio).

---

## Etapa 4 — Comparativo Final ("Depois") e Estratégia de Migração

### 4.1 Quadro Comparativo — Antes vs. Depois

| Métrica / Indicador | Antes (`sgl_legado.py`) | Depois (`sgl/`) | Evolução |
| :--- | :---: | :---: | :---: |
| **Complexidade Ciclomática Máxima (`radon cc`)** | **16** (`C` — `processar_pedido_entrega`) | **5** (`A` — `CalculadoraImposto.calcular`, `CalculadoraDesconto.calcular`) | **-68,8%** |
| **Complexidade Ciclomática Média (`radon cc`)** | **5.50** (`B`) | **1.95** (`A`) | **-64,5%** |
| **Blocos analisados com nota C ou pior** | 2 (`processar_pedido_entrega`, `simular_cotacao_rapida`) | **0** | **100% eliminados** |
| **Índice de Manutenibilidade (`radon mi`)** | `43.36` (`A` limítrofe) | Módulos entre `35.21` e `100.00` (média **67.88**, todos nota `A`) | **+56,5%** na média |
| **Violações de Linter (`flake8 --max-line-length=100`)** | 2 (`E501`, `W292`) | **0** | **-100%** |
| **Cobertura de Testes (`pytest-cov`)** | 0% (sem testes) | **99.76%** (17 testes passando) | **+99,76 p.p.** |
| **Variáveis Globais Mutáveis** | 2 (`DB_ENTREGAS`, `LOGS_SISTEMA`) | **0** | **Eliminadas** |
| **Código Morto (`Dead Code`)** | 1 função (`calcular_rota_antiga_v1`) | **0** | **Eliminado** |
| **Persistência em Contêineres** | Volátil em memória RAM | SQLite / JSON via `RepositorioEntregas` | **Persistente** |
| **Conformidade LGPD (Logs / Relatórios)** | Não conforme (texto puro) | CPF e e-mail mascarados | **Conforme** |

---

### 4.2 Estratégia de Migração — Padrão Estrangulador (*Strangler Fig Pattern*)

Para desacoplar e escalar o módulo de cotações (`ServicoCotacao` / `simular_cotacao_rapida`) do monólito SGL sem interromper a operação em produção, propõe-se a extração gradual para o **Microsserviço de Cotações (`cotacao-service`)** usando o **Padrão Estrangulador**:

```mermaid
flowchart LR
    C["Portal Web / Clientes / SGL Pedido"] --> GW["API Gateway / Reverse Proxy<br/>(Roteador + Canary + Circuit Breaker)"]
    GW -- "Fase 1-2: Tráfego Principal<br/>Fase 3: Tráfego Remanescente" --> MONO["Monólito SGL<br/>(SistemaGestaoLogistica + ServicoCotacao)"]
    GW -. "Fase 1: Shadow Traffic (Assíncrono)<br/>Fase 2-4: Canary (10% -> 50% -> 100%)" .-> MS["Microsserviço de Cotações<br/>(cotacao-service / FastAPI)"]
    MS --> CACHE[("Redis Cache<br/>Tabelas de Frete/UF")]
    MONO --> DB[("SQLite / PostgreSQL<br/>Entregas")]
```

#### Plano Faseado de Roteamento e Migração

1. **Fase 0 — Anti-Corruption Layer (ACL) no Monólito:**
   - Como `ServicoCotacao` já está isolado por contrato (`ResultadoCotacao` em JSON), cria-se um adaptador HTTP opcional dentro do monólito para que `ServicoGestaoLogistica` possa consultar o microsserviço via REST sem alterar regras de negócio.
2. **Fase 1 — *Dark Launch / Shadow Traffic* (0% de impacto ao usuário):**
   - O **API Gateway** continua respondendo todas as requisições `POST /api/v1/cotacoes` pelo monólito SGL, mas espelha (*shadow copy*) 100% das chamadas de forma assíncrona para o `cotacao-service`.
   - Um comparador automático valida paridade de centavos (`valor_frete`, `imposto`, `valor_total` e `prazo_estimado_dias_uteis`) entre o monólito e o microsserviço por 7 dias. Critério de avanço: divergência $= 0\%$.
3. **Fase 2 — *Canary Release* Progressivo (10% $\rightarrow$ 50% $\rightarrow$ 100%):**
   - O API Gateway roteia **10%** das chamadas de cotação (por chave de *feature flag* ou hash de sessão) para o `cotacao-service`.
   - Após 48h com SLIs saudáveis, amplia-se para **50%** e, em seguida, **100%** das requisições externas (Portal Web) e internas (`processar_pedido`).
4. **Fase 3 — Descomissionamento no Monólito:**
   - Com 100% do tráfego estabilizado no `cotacao-service` por 14 dias, o endpoint legado de cotação é desativado e removido do monólito, concluindo o "estrangulamento" do módulo.

#### Resiliência e Plano de Rollback

- **Circuit Breaker e Timeout no Gateway:** chamadas ao `cotacao-service` possuem timeout estrito de `300 ms`. Se 5 falhas consecutivas ou taxa de erro $> 2\%$ ocorrerem em janela de 30s, o circuito abre e faz **fallback imediato** para o `ServicoCotacao` local do monólito.
- **Gatilhos Automáticos de Rollback (SLIs):**
  1. Taxa de erros HTTP `5xx` no `cotacao-service` $> 1\%$ por mais de 2 minutos.
  2. Latência `p95` superior a `250 ms` por mais de 5 minutos.
  3. Qualquer divergência de cálculo financeiro reportada por auditoria ou alerta de contrato JSON.
- **Procedimento de Rollback (< 30 segundos):**
  1. Alterar o peso de roteamento no API Gateway (`cotacao-service: 0%`, `sgl-monolith: 100%`) — operação declarativa sem *redeploy* de contêineres.
  2. Alternar a *feature flag* interna `USE_REMOTE_COTACAO_SERVICE=false` no SGL para que `processar_pedido` utilize imediatamente o motor local.
  3. Preservar logs e métricas do incidente para análise de causa raiz antes de nova tentativa de *Canary*.
