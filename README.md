# Perfis de jogadores da NBA com K-Means

**UFRN · IMD1151 — Ciência de Dados · Unidade 3 · 2026.2**

Quais perfis de jogadores podemos identificar a partir do porte físico, da produção em quadra e das escolhas de arremesso? Como a participação desses perfis varia entre equipes e temporadas?

O projeto analisa **1.441 jogadores** ao longo de **dez temporadas regulares**, de 2015-16 a 2024-25. Cada uma das **5.356 observações** representa um jogador em uma temporada. Assim, um atleta pode aparecer em grupos diferentes ao longo da carreira.

[Análise principal no CP4](CP4_preparacao_clusterizacao.ipynb) · [Como executar](#como-executar) · [Dados para o dashboard](#dados-para-o-dashboard)

## Principais resultados

O perfil de **jogo interior** passou de 30,11% dos registros em 2015-16 para 17,14% em 2024-25. No mesmo período, a participação do perfil **intermediário** passou de 28,00% para 39,93%. Esses percentuais descrevem a composição de cada temporada. Os atletas observados variam de um ano para outro.

![Evolução dos quatro perfis por temporada. C0 corresponde ao perfil intermediário, C1 ao jogo interior, C2 ao perímetro e C3 à criação de jogadas.](graficos/cp4/evolucao_clusters_temporadas_k4_u3.png)

| Grupo | Perfil | Registros | Participação | Característica do grupo |
|---|---|---:|---:|---|
| C0 | Intermediário | 1.836 | 34,28% | Combina diferentes tipos de finalização, com mediana de 6,30 rebotes por 36 minutos. |
| C1 | Jogo interior | 1.145 | 21,38% | Tem a maior mediana de rebotes por 36 minutos (10,59) e a maior participação de enterradas (15,79%). |
| C2 | Perímetro | 1.054 | 19,68% | A mediana da participação dos arremessos de três é de 64,39% das tentativas de quadra. |
| C3 | Criação de jogadas | 1.321 | 24,66% | Tem as maiores medianas de assistências (5,41) e pontos (15,11) por 36 minutos. |

Os nomes descrevem tendências de jogo. Um exemplo do que o agrupamento acrescenta à análise de altura e peso é a comparação entre C0 e C2. A diferença entre suas alturas medianas é de apenas 2,54 cm, enquanto a participação mediana dos arremessos de três difere em 23,72 pontos percentuais.

## Como executar

### 1. Preparar o ambiente

O ambiente usado na análise tem Python 3.12.3. Os comandos abaixo usam o PowerShell no Windows. Quem já tem uma cópia do projeto pode começar na pasta que contém o CP4 e o arquivo `requirements.txt`, pulando os dois primeiros comandos.

```powershell
git clone https://github.com/Kimitayo/nba-kmeans-analysis.git
Set-Location nba-kmeans-analysis
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip install scipy==1.18.1 threadpoolctl==3.8.0 ipykernel==7.4.0 jupyterlab
.\.venv\Scripts\python.exe -m jupyterlab
```

Em Linux ou macOS, crie o ambiente com `python3.12 -m venv .venv` e use `.venv/bin/python` no lugar de `.\.venv\Scripts\python.exe` nos três últimos comandos.

Também é possível abrir o projeto no VS Code com a extensão Jupyter e selecionar o Python da pasta `.venv` como kernel.

### 2. Reproduzir a análise principal

Os dados coletados e as tabelas intermediárias estão versionados no repositório. Para reproduzir o estudo com a mesma base, abra [CP4_preparacao_clusterizacao.ipynb](CP4_preparacao_clusterizacao.ipynb) na raiz do projeto, reinicie o kernel e execute todas as células em ordem. A execução atualiza os arquivos de resultados em `dados/u3/` e as figuras em `graficos/cp4/`.

O CP4 lê as seguintes entradas locais.

| Caminho | Conteúdo |
|---|---|
| `dados/jogadores_por_temporada/` | Estatísticas anuais dos jogadores |
| `dados/perfis_por_temporada/` | Características físicas e indicadores de eficiência |
| `dados/arremessos/` | Eventos individuais organizados por temporada e jogador |
| `dados/cp3/base_peso_arremessos.csv.gz` | Eventos tratados, mantidos no formato compactado |
| `dados/cp3/resumo_perfil_tipo_cp3.csv` | Tentativas e acertos por jogador, temporada e tipo de finalização |

### 3. Conferir os resultados

Depois da seção 5.15, execute esta verificação em uma célula de código na raiz do projeto.

```python
from pathlib import Path
import pandas as pd

pasta = Path("dados/u3/dashboard")
jogadores = pd.read_csv(pasta / "jogadores.csv")
eventos = pd.read_csv(pasta / "arremessos.csv", usecols=["PERIOD", "TENTATIVAS"])

assert not jogadores.duplicated(["PLAYER_ID", "SEASON"]).any()
assert len(jogadores) == 5356
assert jogadores["PLAYER_ID"].nunique() == 1441
assert jogadores["SEASON"].nunique() == 10
assert jogadores["CLUSTER"].nunique() == 4
assert eventos["TENTATIVAS"].sum() == 2098123
assert eventos.loc[eventos["PERIOD"] == 1, "TENTATIVAS"].sum() == 543555
print("Totais e chaves conferidos.")
```

Esses valores correspondem ao recorte de dados deste estudo. Uma nova coleta pode trazer revisões das estatísticas históricas.

## Origem dos dados e sequência completa

Os dados das temporadas regulares foram obtidos do [NBA Stats](https://www.nba.com/stats/) por meio da biblioteca [nba_api](https://github.com/swar/nba_api). O CP1 consulta `LeagueDashPlayerStats`, `LeagueDashPlayerBioStats` e `ShotChartDetail`.

Para repetir a coleta, instale também `nba_api` e `requests` com `.\.venv\Scripts\python.exe -m pip install nba_api requests` no PowerShell. Essa etapa requer acesso à internet e pode demorar porque as consultas de arremessos são feitas por jogador e temporada. O CP1 reaproveita arquivos existentes. Para uma coleta integral, use uma cópia separada do projeto com as pastas de entrada vazias.

| Etapa | Notebook | Finalidade |
|---|---|---|
| 1 | [CP1 — Coleta](CP1_nba.ipynb) | Obter e auditar dados de jogadores, perfis físicos e arremessos. |
| 2 | [CP2 — Limpeza e exploração](CP2_limpeza_EDA.ipynb) | Tratar eventos, investigar altura e arremessos e exportar a base compactada. |
| 3 | [CP3 — Peso e arremessos](CP3_peso_arremesso.ipynb) | Relacionar peso, altura e temporada aos tipos de finalização e gerar o resumo por perfil. |
| 4 | [CP4 — Agrupamento e interpretação](CP4_preparacao_clusterizacao.ipynb) | Construir atributos, comparar modelos, interpretar os perfis e exportar as tabelas do dashboard. |

## Como os grupos foram definidos

O **modelo A**, escolhido para as análises finais, usa nove atributos. São altura, peso, pontos, rebotes e assistências por 36 minutos, eficiência de pontuação (TS%) e as participações de arremessos de três, bandejas e enterradas nas tentativas de quadra.

O pré-processamento incluiu a transformação de Yeo-Johnson em cinco atributos e o escalonamento com MinMaxScaler. O K-Means foi ajustado com `random_state=42` e `n_init=20`. A maior silhueta ocorreu com dois grupos. A escolha de **quatro grupos** permitiu distinguir estilos ofensivos úteis para a comparação entre jogadores. As projeções por PCA servem para visualizar os grupos após o ajuste.

O **modelo B** acrescentou perdas de bola por 36 minutos e pontos por tentativa de três e de bandeja. A necessidade de observar ambos os tipos de tentativa reduziu a amostra para 4.935 registros. Dos 1.145 registros de jogo interior do modelo A, 252 ficaram de fora.

Para separar o efeito da mudança de amostra do efeito dos novos atributos, o modelo A foi reajustado nas mesmas 4.935 observações de B. Com quatro grupos e após alinhar os rótulos, **4.705 registros (95,34%)** permaneceram em grupos correspondentes. A maior cobertura do modelo A pesou na escolha final.

As seções 5.1 a 5.8 relacionam os perfis a idade, temporada, equipe e finalizações. As seções 5.9 a 5.14 apresentam o índice de decisão, a nota de desempenho, a ficha individual, a busca por jogadores semelhantes e a seleção de candidatos por perfil.

## Dados para o dashboard

A seção 5.15 exporta quatro tabelas para `dados/u3/dashboard/`. A interface interativa e a publicação do aplicativo estão pendentes.

| Arquivo | Unidade de cada linha | Uso |
|---|---|---|
| `jogadores.csv` | Jogador e temporada | Perfil físico, minutos, grupo, índice e nota |
| `matriz_a.csv` | Jogador e temporada | Busca por similaridade nos nove atributos escalonados |
| `arremessos.csv` | Jogador, temporada, equipe, período e categorias de arremesso | Tentativas, acertos e pontos de quadra, inclusive no primeiro quarto |
| `indice_equipes.csv` | Equipe e temporada | Médias do índice de decisão com e sem corte de minutos |

Use `PLAYER_ID` e `SEASON` para relacionar as tabelas de jogadores, similaridade e arremessos. Em `arremessos.csv`, some `TENTATIVAS` para contar finalizações. Agregue os eventos antes de combiná-los com totais anuais para evitar duplicar minutos e pontos.

Quando o atleta atuou por mais de uma equipe na temporada, a tabela anual usa `MULTI`. Para atribuir uma finalização à equipe correta, consulte `TEAM_ID` na tabela de arremessos.

## Limites de interpretação

- A amostra cobre temporadas regulares. Os resultados não descrevem o desempenho nos playoffs.
- A análise de jogadas cobre tentativas de quadra. Os pontos calculados a partir dos eventos excluem lances livres.
- O índice de decisão aproxima criação, perdas de bola e eficiência. As opções de passe e a pressão defensiva em cada lance não foram observadas.
- A nota geral depende dos pesos e do tempo de participação. A comparação de candidatos deve considerar a temporada e o perfil desejado. Avaliar uma contratação também exige informações sobre salários, contratos e disponibilidade.
