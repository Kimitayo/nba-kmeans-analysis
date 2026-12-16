# CourtLab em Streamlit

O painel reúne as dez temporadas regulares da NBA entre 2015/16 e 2024/25. A pasta inclui o aplicativo e as quatro tabelas compactadas do CP4. O painel lê os dados locais sem consultar a API da NBA.

![Visão geral do CourtLab](previa.png)

## Abrir no Windows

Extraia o ZIP e clique duas vezes em **Abrir CourtLab.cmd**. O atalho usa um ambiente Python próprio em `%LOCALAPPDATA%\CourtLabNBA\venv`. A primeira instalação exige Python 3.12 e conexão para baixar as dependências. Nas próximas vezes é possível usar o painel sem internet.

Abra [o painel local](http://127.0.0.1:8502/) e mantenha o terminal aberto enquanto apresenta. Para encerrar o servidor, pressione Ctrl+C no terminal. Se já houver outro aplicativo Streamlit na porta 8502, escolha outra porta no comando abaixo.

## Executar pelo terminal

Na pasta que contém `app.py`, com um ambiente Python 3.12 ativo, execute

```sh
python -m pip install -r requirements.txt
python -m streamlit run app.py --server.port=8502
```

## Roteiro de demonstração

1. Em **Visão geral**, explore os pontos do mapa e alterne entre PCA, altura e peso, produção e decisão. Os filtros atualizam as contagens e as distribuições. Cada registro representa um jogador em uma temporada.
2. Em **Ranking**, escolha 2024-25, Perímetro e 500 minutos ou mais. Entre 62 atletas, Derrick White lidera com nota 66,55. Use o botão para abrir a ficha.
3. Em **Jogadores**, confira o histórico de cada temporada e os cinco atletas mais próximos nos nove atributos do modelo. Em **Comparar**, selecione dois atletas ou duas temporadas de um atleta. O radar usa os percentis da temporada de cada um.
4. Em **Arremessos**, o primeiro quarto soma 543.555 tentativas. Filtre por equipe, jogador, tipo de movimento e valor da cesta. Aqui cada lance pertence à equipe em que ocorreu. Nas estatísticas anuais, MULTI indica quem atuou em várias equipes.
5. Em **Método**, consulte a escolha de quatro grupos, as medianas, a nota, o índice de decisão e as médias por equipe.

Cada tela guarda seus próprios filtros. Os botões de download geram CSV compatível com o Excel em português.

## Atualizar os dados

No repositório completo, execute a seção 5.15 do CP4. Na pasta do aplicativo, rode `python preparar.py`. O script lê as tabelas de `../dados/u3/dashboard/` e `../dados/u3/avaliacao_k_u3.csv` e atualiza os arquivos Parquet da pasta `base/`. O agrupamento e as notas vêm do CP4. O script calcula a projeção PCA para o mapa e verifica os totais dos lances.
