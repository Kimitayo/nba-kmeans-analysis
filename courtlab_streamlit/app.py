"""CourtLab. Execute com streamlit run app.py."""
from pathlib import Path
from html import escape
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parent
st.set_page_config(page_title="CourtLab • NBA", page_icon="🏀", layout="wide",
                   initial_sidebar_state="collapsed")
st.markdown("<style>" + (ROOT / "style.css").read_text(encoding="utf8") + "</style>",
            unsafe_allow_html=True)
PROFILES = ["Intermediário", "Jogo interior", "Perímetro", "Criação de jogadas"]
BLUE, ORANGE, TEAL, PURPLE = "#346DEA", "#FA793D", "#0BB491", "#8960DD"
COLORS = dict(zip(PROFILES, [BLUE, ORANGE, TEAL, PURPLE]))
LABEL = dict(PLAYER_NAME="Jogador", TEAM_ABBREVIATION="Equipe", SEASON="Temporada",
             PERFIL="Perfil", AGE="Idade", MIN="Minutos", GP="Jogos", PPG="Pontos/jogo",
             MPG="Min/jogo", NOTA_GERAL="Nota geral", INDICE_DECISAO="Decisão",
             PTS_36="Pontos / 36", AST_36="Assistências / 36", REB_36="Rebotes / 36",
             TOV_36="Perdas / 36", STL_36="Roubos / 36", BLK_36="Tocos / 36",
             SHARE_3PT="Bolas de três (%)", SHARE_BANDEJAS="Bandejas (%)",
             SHARE_ENTERRADAS="Enterradas (%)", SHARE_OUTRAS="Outras (%)",
             TS="TS (%)", ALTURA_CM="Altura (cm)", PESO_KG="Peso (kg)",
             PC1="Componente 1", PC2="Componente 2", AST_TOV_RATIO="Assistências / perda",
             ACTION_TYPE="Movimento", TENTATIVAS="Tentativas", ACERTOS="Acertos",
             PTS_QUADRA="Pontos", FG="Acerto (%)", PPA="Pontos / tentativa",
             TIME="Equipe", DIST="Distância", MEDIA="Decisão média", TOTAL="Registros",
             COM_INDICE="Com índice", MEDIA_100_MIN="Média com 100+ min")
SCORE = ["NOTA_GERAL", "INDICE_DECISAO", "PTS_36", "REB_36", "AST_36"]
ANNUAL = ["PLAYER_NAME", "SEASON", "TEAM_ABBREVIATION", "PERFIL", "AGE", "GP", "MIN",
          "PPG", *SCORE, "TS", "TOV_36", "ALTURA_CM", "PESO_KG", "SHARE_3PT"]
STATS = ["PTS_36", "REB_36", "AST_36", "STL_36", "BLK_36", "TOV_36", "TS", "INDICE_DECISAO"]
STATE = st.session_state


@st.cache_data(show_spinner=False)
def load(name, version):
    return pd.read_parquet(ROOT / "base" / (name + ".parquet"))


def data(name):
    return load(name, (ROOT / "base" / (name + ".parquet")).stat().st_mtime_ns)


J = data("jogadores").set_index("ID", drop=False)
SEASONS = sorted(J.SEASON.unique(), reverse=True)
TEAMS = sorted(set(J.TEAM_ABBREVIATION) - {"MULTI"})
NAMES = sorted(J.PLAYER_NAME.unique())
ALL = "Todas"
ALL_PROFILES = "Todos"


def fmt(x, d=0):
    return "—" if pd.isna(x) else f"{x:,.{d}f}".translate(str.maketrans(",.", ".,"))


def html(txt):
    st.markdown(txt, unsafe_allow_html=True)


def card(k):
    return st.container(key="card" + k, border=True)


def heading(title, sub=""):
    html(f'<div class="heading">{escape(title)}</div><div class="hint">{escape(sub)}</div>')


def hero(title, subtitle):
    html(f'''<div class="hero"><div class="label">NBA &nbsp; / &nbsp; 2015–2025</div>
    <h1>{title}</h1><div class="sub">{subtitle}</div>
    <svg viewBox="0 0 480 140" fill="none" aria-hidden="true">
    <g transform="rotate(-18 253 70)" stroke="#86adf3" stroke-width="1.5" opacity=".5">
    <rect x="65" y="-105" width="365" height="326" rx="3"/>
    <path d="M430 -76 H353 A155 155 0 0 0 353 192 H430 M430 7 H303 V109 H430"/>
    <circle cx="303" cy="58" r="51"/><circle cx="65" cy="58" r="51"/>
    <path d="M406 40 V76 M394 32 A26 26 0 0 0 394 84"/>
    <circle cx="398" cy="58" r="7" stroke="#fff"/></g>
    <g transform="translate(322 80) rotate(26)" stroke="#132d55" stroke-width="4.5">
    <circle r="71" fill="#ff8546"/><path d="M-71 0H71 M0 -71V71 M-46 -54 Q-6 0 -46 54 M46 -54 Q6 0 46 54"/>
    </g></svg></div>''')


def chart(fig, height=310, margin=None, **kw):
    fig.update_layout(template="plotly_white", height=height, separators=",.",
        font=dict(family="Segoe UI, Arial", size=12, color="#566885"),
        margin=margin or dict(t=12, b=15, l=10, r=17), paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)", hoverlabel=dict(bgcolor="#102342",font_color="white"),
        legend=dict(orientation="h", x=.5, xanchor="center", y=1.02, yanchor="bottom",
                    itemsizing="constant", font_size=12))
    fig.update_xaxes(gridcolor="#eaf0f7", zeroline=False, automargin=True, title_font_size=12)
    fig.update_yaxes(gridcolor="#eaf0f7", zeroline=False, automargin=True, title_font_size=12)
    return st.plotly_chart(fig, theme=None, width="stretch",
        config={"displaylogo":False,"displayModeBar":False,"scrollZoom":False}, **kw)


def metrics(items):
    with st.container(key="kpis"):
        for col, it in zip(st.columns(len(items)), items):
            col.metric(it[0], it[1], chart_data=it[2] if len(it)>2 and len(it[2])>1 else None,
                       chart_type="line")


def download(df, name):
    st.download_button("Baixar CSV", df.rename(columns=LABEL).to_csv(index=False, sep=";", decimal=",")
                       .encode("utf-8-sig"), name+".csv", "text/csv", icon=":material/download:",
                       key="csv_"+name, on_click="ignore")


def table(df, h=315, pick=False, key=None):
    result = st.dataframe(df.rename(columns=LABEL).round(2), hide_index=True, width="stretch",
                height=min(h, 38+35*len(df)), on_select="rerun" if pick else "ignore",
                selection_mode="single-row", key=key)
    if pick and result.selection.rows:
        ix = result.selection.rows[0]
        if ix < len(df):
            offer(J.loc[df.index[ix]], "ficha_"+key)


def save(k):
    STATE[k] = STATE["_w_"+k]


def select(label, options, k, default=None, fmt_func=str, hide=False):
    opts = list(options)
    value = STATE.get(k, default)
    if value not in opts:
        value = opts[0]
    STATE[k] = value
    wkey = "_w_"+k
    if STATE.get(wkey) != value:
        STATE[wkey] = value
    return st.selectbox(label,opts,index=None,key=wkey,format_func=fmt_func,
        label_visibility="collapsed" if hide else "visible",on_change=save,args=(k,))


def reset(prefix):
    for k in list(STATE):
        if k.startswith((prefix, "_w_"+prefix)):
            del STATE[k]


def filters(prefix):
    rank, shots = prefix=="rk_", prefix=="sh_"
    with card("filter"):
        cols = st.columns([1.22,1.12,1.45,1.25,1.15,.9] if rank else [1.25,1.12,1.46,1.22,.83],
                          vertical_alignment="bottom")
        with cols[0]:
            year=select("Temporada", SEASONS if rank else [ALL]+SEASONS, prefix+"year")
        with cols[1]:
            team=select("Equipe do lance" if shots else "Equipe", [ALL]+TEAMS+([] if shots else ["MULTI"]),prefix+"team")
        with cols[2]:
            prof=select("Perfil", [ALL_PROFILES]+PROFILES,prefix+"profile")
        with cols[3]:
            mins=select("Minutos na temporada", [100,500,1000,1500,2000] if rank else [0,100,500,1000,1500,2000],
                        prefix+"mins",500 if rank else 0,lambda x:fmt(x)+" ou mais" if x else "Sem mínimo")
        order=None
        if rank:
            with cols[4]:
                order=select("Ordenar por",SCORE,prefix+"order",fmt_func=LABEL.get)
        cols[-1].button("Limpar",key="reset"+prefix,icon=":material/restart_alt:",on_click=reset,
                        args=(prefix,),width="stretch")
    df=J[J.MIN>=mins]
    if year!=ALL:
        df=df[df.SEASON==year]
    if prof!=ALL_PROFILES:
        df=df[df.PERFIL==prof]
    if team!=ALL and not shots:
        df=df[df.TEAM_ABBREVIATION==team]
    return df,team,order


def empty():
    st.info("Nenhum resultado para esta combinação. Tente outra temporada ou limpe os filtros.")


def open_profile(name,season):
    STATE["person"], STATE["year_player"], STATE["page"] = name,season,"Jogadores"


def offer(row, key):
    st.button(f"Ver {row.PLAYER_NAME} em {row.SEASON}", key=key, icon=":material/person_search:",
              on_click=open_profile, args=(row.PLAYER_NAME,row.SEASON))


def lines(df, height=276, suffix=""):
    fig=go.Figure()
    for i,c in enumerate(df.columns):
        fig.add_scatter(x=df.index.tolist(),y=df[c].tolist(),name=LABEL.get(c,c),
            mode="lines+markers",line=dict(color=COLORS.get(c,[BLUE,ORANGE,TEAL,PURPLE][i%4]),width=3),
            marker_size=6,hovertemplate="%{x} • %{y:.2f}"+suffix+"<extra>%{fullData.name}</extra>")
    fig.update_yaxes(ticksuffix=suffix, rangemode="tozero")
    if df.index.dtype=="object":
        fig.update_xaxes(type="category")
    chart(fig,height)


def distribution(df):
    counts=df.PERFIL.value_counts().reindex(PROFILES,fill_value=0)
    fig=go.Figure(go.Pie(labels=PROFILES,values=counts.tolist(),hole=.74,sort=False,
        direction="clockwise",textinfo="none",marker=dict(colors=list(COLORS.values()),line_color="white",line_width=3),
        hovertemplate="%{label}<br>%{value} registros<extra></extra>",showlegend=False))
    fig.add_annotation(text=f"<b>{fmt(len(df))}</b><br><span style='font-size:12px;color:#63738c'>registros</span>",
                       font=dict(size=25,color="#142847"),x=.5,y=.5,showarrow=False)
    chart(fig,194,dict(t=3,b=3,l=0,r=0))
    html("".join(f'<div class="legend"><i class="dot" style="background:{COLORS[c]}"></i>{c}'
                 f'<b>{fmt(v/len(df)*100,1)}%</b></div>' for c,v in counts.items()))


def scatter(df):
    options={"Projeção PCA":("PC1","PC2"),"Altura e peso":("ALTURA_CM","PESO_KG"),
             "Pontos e assistências":("PTS_36","AST_36"),"Decisão e perdas":("INDICE_DECISAO","TOV_36")}
    left,right=st.columns([1.8,1])
    with left:
        heading("Mapa de perfis","Selecione um ponto para abrir a ficha do jogador.")
    with right:
        view=select("Eixos do mapa",options,"map",hide=True)
    x,y=options[view]
    visible=df.dropna(subset=[x,y])
    if visible.empty:
        return empty()
    fig=go.Figure()
    for p in PROFILES:
        sub=visible[visible.PERFIL==p]
        if len(sub):
            fig.add_trace(go.Scattergl(x=sub[x].tolist(),y=sub[y].tolist(),mode="markers",
               name=p,customdata=sub[["ID","PLAYER_NAME","SEASON","TEAM_ABBREVIATION"]].values.tolist(),
               marker=dict(size=5 if len(df)>1200 else 9,opacity=.62 if len(df)>1200 else .85,color=COLORS[p]),
               hovertemplate="<b>%{customdata[1]}</b> • %{customdata[2]} • %{customdata[3]}<br>"+
                  p+"<br>"+LABEL[x]+" %{x:.2f}<br>"+LABEL[y]+" %{y:.2f}<extra></extra>"))
    fig.update_layout(xaxis_title=LABEL[x],yaxis_title=LABEL[y],dragmode=False,clickmode="event+select")
    event=chart(fig,320,on_select="rerun",selection_mode="points",key="map_"+view)
    if event.selection.points:
        pid=int(event.selection.points[-1]["customdata"][0])
        if pid in visible.index:
            offer(J.loc[pid],"map_open")
    elif x=="PC1":
        st.caption(f"Os dois eixos resumem {fmt(J.VARIANCIA.iat[0],2)}% da variância dos nove atributos.")
    else:
        st.caption(f"{fmt(len(visible))} registros com os dois indicadores disponíveis.")


def overview():
    hero("Perfis de jogadores da NBA","Explore quatro estilos de jogo ao longo de dez temporadas regulares.")
    df,_,_=filters("ov_")
    if df.empty:
        return empty()
    g=df.groupby("SEASON")
    metrics([("Jogadores",fmt(df.PLAYER_ID.nunique()),g.PLAYER_ID.nunique().tolist()),
             ("Registros anuais",fmt(len(df)),g.size().tolist()),
             ("Arremessos",fmt(df.FGA.sum()),g.FGA.sum().tolist()),
             ("Média de pontos/jogo",fmt(df.PPG.mean(),1),g.PPG.mean().tolist())])
    left,right=st.columns([1.95,1])
    with left,card("map"):
        scatter(df)
    with right,card("donut"):
        heading("Distribuição dos perfis","Participação no recorte selecionado")
        distribution(df)
    left,right=st.columns([1.36,1])
    with left,card("trend"):
        heading("Evolução dos perfis")
        kind=st.pills("Indicador",["Participação","Pontos por idade","Decisão média"],default="Participação",label_visibility="collapsed") or "Participação"
        if kind=="Pontos por idade":
            age=st.slider("Faixa etária",int(J.AGE.min()),int(J.AGE.max()),(23,29))
            df2=df[df.AGE.between(*age)]
            trend=df2.groupby(["SEASON","PERFIL"]).PPG.mean().unstack()
            st.caption("Média de pontos por jogo dos atletas da faixa etária selecionada.")
        elif kind=="Participação":
            trend=pd.crosstab(df.SEASON,df.PERFIL,normalize="index")*100
        else:
            trend=df.groupby(["SEASON","PERFIL"]).INDICE_DECISAO.mean().unstack()
        if trend.dropna(how="all").empty:
            empty()
        else:
            lines(trend,260,"%" if kind=="Participação" else "")
    with right,card("top"):
        heading("Maiores notas","Mínimo de 500 minutos por temporada")
        top=df[df.MIN>=500].dropna(subset=["NOTA_GERAL"]).nlargest(8,"NOTA_GERAL")
        if top.empty:
            empty()
        else:
            table(top[["PLAYER_NAME","SEASON","NOTA_GERAL"]],330,True,"top")
    with card("data"):
        heading("Dados do recorte","MULTI reúne atletas que jogaram por mais de uma equipe no mesmo ano.")
        table(df[ANNUAL])
        download(df[ANNUAL],"perfis")

def picker(key,default):
    a,b=st.columns([2,1])
    with a:
        name=select("Jogador",NAMES,key,default)
    hist=J[J.PLAYER_NAME==name].sort_values("SEASON",ascending=False)
    with b:
        year=select("Temporada",hist.SEASON,"year_"+("player" if key=="person" else key))
    return hist[hist.SEASON==year].iloc[0],hist


def bio(p):
    color=COLORS[p.PERFIL]
    html(f'<div class="player">{escape(p.PLAYER_NAME)}</div>'
         f'<span class="tag" style="color:{color};background:{color}15">{p.PERFIL}</span>'
         f' &nbsp; {p.TEAM_ABBREVIATION} &nbsp; · &nbsp; {fmt(p.AGE)} anos &nbsp; · &nbsp; '
         f'{fmt(p.ALTURA_CM,1)} cm &nbsp; · &nbsp; {fmt(p.PESO_KG,1)} kg')
    st.caption(f"{p.SEASON}  •  {fmt(p.GP)} jogos  •  {fmt(p.MIN)} minutos  •  {fmt(p.MPG,1)} min/jogo")


def bars(index, values, color=BLUE, height=260, suffix="", decimals=1):
    colors=[color]*len(index) if isinstance(color,str) else color
    fig=go.Figure(go.Bar(x=list(values),y=list(index),orientation="h",marker_color=colors,
        text=[fmt(v,decimals)+suffix for v in values],textposition="outside",cliponaxis=False,
        hovertemplate="%{y}  %{text}<extra></extra>",width=.55))
    fig.update_xaxes(visible=False,range=[0,max(max(values)*1.25,.01)])
    fig.update_yaxes(autorange="reversed",type="category",showgrid=False)
    chart(fig,height,dict(t=6,b=5,l=7,r=40))


def player():
    hero("Ficha do jogador","Acompanhe a carreira e encontre atletas com características semelhantes.")
    with card("bio"):
        p,hist=picker("person","Derrick White")
        bio(p)
    metrics([("Nota geral",fmt(p.NOTA_GERAL,2)),("Índice de decisão",fmt(p.INDICE_DECISAO,2)),
             ("Pontos por jogo",fmt(p.PPG,1)),("Eficiência (TS)",fmt(p.TS,1)+"%")])
    a,b=st.columns(2)
    with a,card("history"):
        heading("Produção por 36 minutos","Temporadas com registros no estudo")
        lines(hist.set_index("SEASON").sort_index()[["PTS_36","REB_36","AST_36"]])
    with b,card("shots"):
        heading("Escolha de arremessos",fmt(p.FGA)+" tentativas na temporada")
        bars(["Três pontos","Bandejas","Enterradas","Outras"],[p.SHARE_3PT,p.SHARE_BANDEJAS,
             p.SHARE_ENTERRADAS,p.SHARE_OUTRAS],[BLUE,TEAL,ORANGE,PURPLE],276,"%")
    with card("sim"):
        heading("Jogadores semelhantes","Distância euclidiana nos nove atributos do modelo A. Mesma temporada e pelo menos 100 minutos.")
        v=[f"X{k}" for k in range(9)]
        pool=J[(J.SEASON==p.SEASON)&(J.MIN>=100)&(J.PLAYER_ID!=p.PLAYER_ID)].copy()
        pool["DIST"]=np.linalg.norm(pool[v].values-p[v].to_numpy(dtype=float),axis=1)
        near=pool.nsmallest(5,"DIST")
        table(near[["PLAYER_NAME","TEAM_ABBREVIATION","PERFIL","DIST","NOTA_GERAL","PTS_36","AST_36","REB_36"]],
              pick=True,key="neighbors_"+str(p.ID))
    with card("log"):
        heading("Histórico por temporada")
        cols=ANNUAL[1:]+["AST_TOV_RATIO","STL_36","BLK_36"]
        table(hist[cols])
        st.caption("O traço indica uma métrica indisponível. A nota exige 100 minutos e todos os componentes válidos.")
        download(hist[["PLAYER_NAME"]+cols],"historico")


def compare():
    hero("Comparar jogadores","Escolha dois atletas ou compare o mesmo jogador em temporadas diferentes.")
    players=[]
    for i,col in enumerate(st.columns(2)):
        with col,card("bio"+str(i)):
            p,_=picker("cmp"+str(i),["Nikola Jokić","Shai Gilgeous-Alexander"][i])
            players.append(p)
            bio(p)
    a,b=st.columns([1.1,1])
    with a,card("radar"):
        heading("Posição na liga","Percentil de cada jogador entre os registros da própria temporada")
        cols=["PTS_36","AST_36","REB_36","BLK_36","STL_36","TS"]
        axes=["Pontos","Assistências","Rebotes","Tocos","Roubos","TS"]
        fig=go.Figure()
        labels=[]
        for i,p in enumerate(players):
            tag=("A" if i==0 else "B")+" • "+p.PLAYER_NAME+" ("+p.SEASON+")"
            labels.append(tag)
            values=J[J.SEASON==p.SEASON][cols].rank(method="max",pct=True).loc[p.ID].values*100
            fig.add_scatterpolar(r=[*values,values[0]],theta=axes+axes[:1],name=tag,
                fill="toself",line_color=[BLUE,ORANGE][i],fillcolor=["rgba(52,109,234,.15)","rgba(250,121,61,.15)"][i],
                hovertemplate="%{theta} • %{r:.1f}<extra>%{fullData.name}</extra>")
        fig.update_layout(polar=dict(bgcolor="white",radialaxis=dict(range=[0,100],showticklabels=False,
            ticks="",gridcolor="#dfe7f2"),angularaxis=dict(gridcolor="#dfe7f2")))
        chart(fig,400,dict(t=75,b=30,l=55,r=64))
    with b,card("cmpstats"):
        heading("Indicadores da temporada","Valores observados de A e B")
        keys=["NOTA_GERAL","PPG",*STATS,"SHARE_3PT","AST_TOV_RATIO"]
        result=pd.DataFrame({"Indicador":[LABEL[k] for k in keys],
            **{label[0]+" • "+p.PLAYER_NAME:p[keys].values.astype(float) for label,p in zip(labels,players)}})
        table(result,470)
    download(J.loc[[p.ID for p in players],ANNUAL],"comparacao")


def ranking():
    hero("Ranking de jogadores","Encontre os destaques de cada função e compare o desempenho por temporada.")
    df,_,order=filters("rk_")
    df=df.dropna(subset=["NOTA_GERAL",order]).sort_values([order,"MIN"],ascending=False).copy()
    if df.empty:
        return empty()
    df["Posição"]=np.arange(1,len(df)+1)
    a,b=st.columns([1.75,1])
    with a,card("leader"):
        heading("Destaques em "+df.SEASON.iat[0],LABEL[order]+" nos dez primeiros lugares")
        top=df.head(10)
        bars(top.PLAYER_NAME,top[order],[COLORS[p] for p in top.PERFIL],330,decimals=2)
    with b,card("winner"):
        heading("Líder do recorte",fmt(len(df))+" jogadores com nota")
        p=df.iloc[0]
        bio(p)
        st.metric(LABEL[order],fmt(p[order],2))
        offer(p,"rankfirst")
    with card("ranking"):
        heading("Classificação completa","Selecione uma linha para acessar a ficha. Os filtros preservam a nota original do CP4.")
        show=df[["Posição","PLAYER_NAME","TEAM_ABBREVIATION","PERFIL","NOTA_GERAL","INDICE_DECISAO",
                 "MIN","PTS_36","REB_36","AST_36","AGE","TS","SHARE_3PT"]]
        table(show,466,True,"ranking")
        download(df[["Posição"]+ANNUAL],"ranking_"+df.SEASON.iat[0])


def shots():
    hero("Arremessos de quadra","Explore os movimentos, as tentativas e os pontos pela equipe de cada lance.")
    df,team,_=filters("sh_")
    if df.empty:
        return empty()
    ar=data("arremessos")
    ar=ar[ar.ID.isin(df.index)]
    if team!=ALL:
        ar=ar[ar.TIME==team]
    with card("period"):
        c1,c2,c3,c4=st.columns([1,1.1,1.4,1.45])
        with c1:
            period=select("Período",["Jogo inteiro","1º quarto","2º quarto","3º quarto","4º quarto","Prorrogação"],"sh_period","1º quarto")
        with c2:
            val=select("Valor da cesta",[ALL,"2 pontos","3 pontos"],"sh_value")
        with c3:
            name=select("Jogador",["Todos"]+sorted(df.loc[df.index.isin(ar.ID),"PLAYER_NAME"].unique()),"sh_who")
        with c4:
            action=select("Movimento",["Todos"]+sorted(ar.ACTION_TYPE.unique().tolist()),"sh_act")
    if period!="Jogo inteiro":
        ar=ar[ar.PERIOD>=5] if period=="Prorrogação" else ar[ar.PERIOD==int(period[0])]
    if val!=ALL:
        ar=ar[ar.VALOR==int(val[0])]
    if name!="Todos":
        ar=ar[ar.ID.isin(df.index[df.PLAYER_NAME==name])]
    if action!="Todos":
        ar=ar[ar.ACTION_TYPE==action]
    if ar.empty:
        return empty()
    n=ar.TENTATIVAS.sum()
    metrics([("Tentativas",fmt(n)),("Acertos",fmt(ar.ACERTOS.sum())),
             ("Aproveitamento",fmt(ar.ACERTOS.sum()/n*100,1)+"%"),("Pontos de quadra",fmt(ar.PTS_QUADRA.sum()))])

    def aggregate(field):
        g=ar.groupby(field,observed=True)[["TENTATIVAS","ACERTOS","PTS_QUADRA"]].sum().reset_index()
        g["FG"]=g.ACERTOS/g.TENTATIVAS*100
        g["PPA"]=g.PTS_QUADRA/g.TENTATIVAS
        return g.sort_values("TENTATIVAS",ascending=False)
    a,b=st.columns([1.05,1])
    with a,card("moves"):
        heading("Movimentos mais frequentes","Até dez tipos de arremesso, por volume")
        move=aggregate("ACTION_TYPE")
        bars(move.ACTION_TYPE.head(10),move.TENTATIVAS.head(10),ORANGE,340,decimals=0)
    with b,card("teams"):
        heading("Desempenho por equipe","Os atletas transferidos aparecem na equipe de cada tentativa.")
        teams=aggregate("TIME")
        table(teams,340)
    with card("shotslist"):
        heading("Resultados por movimento","Os pontos de quadra excluem lances livres. As categorias seguem o NBA Stats.")
        table(move)
        download(move,"arremessos")
        download(teams,"equipes")


def method():
    hero("Método e indicadores","Como o estudo agrupou os jogadores e calculou as notas.")
    a,b=st.columns([1.25,1])
    with a,card("k"):
        heading("Escolha do número de grupos","Silhueta média em uma amostra fixa de 2.000 registros")
        av=data("avaliacao")
        lines(av.pivot(index="K",columns="ESCALONAMENTO",values="SILHOUETTE"))
        st.write("Com MinMax, dois grupos tiveram a maior silhueta (0,317). Escolhemos quatro (0,230) para distinguir estilos de jogo, com pelo menos 1.054 registros em cada grupo.")
    with b,card("model"):
        heading("Modelo A • K-Means")
        st.write("Cada linha representa um jogador em uma temporada regular. Os nove atributos combinam altura, peso, pontos, rebotes e assistências por 36 minutos, eficiência (TS) e proporções de bolas de três, bandejas e enterradas.")
        st.write("O CP4 aplicou Yeo-Johnson a cinco atributos e usou MinMax. A projeção PCA serve para visualizar os grupos.")
        st.write("O modelo B acrescentou perdas e rendimento em bolas de três e bandejas. Nos 4.935 registros comuns, 95,34% mantiveram o perfil. O modelo A preserva 421 registros adicionais.")
    with card("methods"):
        heading("Medianas por perfil")
        table(J.groupby("PERFIL")[["ALTURA_CM","PESO_KG","PTS_36","REB_36","AST_36","TS","SHARE_3PT","SHARE_BANDEJAS","SHARE_ENTERRADAS"]].median().reindex(PROFILES).reset_index())
        st.markdown("**Índice de decisão**  \nParticipação em assistências (30%), assistências por perda (30%), perdas por 36 minutos em escala invertida (20%) e TS (20%). São percentis anuais. O índice é indireto e fica indisponível quando não há perdas registradas.")
        st.markdown("**Nota geral**  \nPontos (30%), decisão (30%), rebotes (20%), roubos (10%) e tocos (10%). As contagens usam taxas por 36 minutos. O corte mínimo é de 100 minutos. A nota depende dos pesos e não considera salários, contratos ou lesões.")
        st.caption("TS mede a eficiência de pontuação e inclui lances livres. A média de pontos por jogo na visão geral dá o mesmo peso a cada registro anual.")
    with st.expander("Índice de decisão por equipe e temporada"):
        year=select("Temporada de referência",SEASONS,"methodyear")
        scores=data("equipes")
        table(scores[scores.SEASON==year].sort_values("MEDIA",ascending=False))


PAGES={"Visão geral":overview,"Jogadores":player,"Comparar":compare,
       "Arremessos":shots,"Ranking":ranking,"Método":method}
with st.container(key="nav"):
    logo,menu=st.columns([1,5],vertical_alignment="center")
    with logo:
        html('''<div class="brand"><svg viewBox="0 0 40 40" aria-hidden="true">
        <g transform="translate(20 20) rotate(32)" fill="none" stroke="#102342" stroke-width="2">
        <circle r="18" fill="#ff8546"/><path d="M0 -18V18M-18 0H18M-11 -14Q0 0 -11 14M11 -14Q0 0 11 14"/>
        </g></svg><div>Court<span>Lab</span></div></div>''')
    with menu:
        if not STATE.get("page"):
            STATE["page"]="Visão geral"
        page=st.pills("Navegação",list(PAGES),key="page",
                      label_visibility="collapsed") or "Visão geral"
PAGES[page]()
st.caption("CourtLab   /   NBA Stats   •   Temporadas regulares de 2015/16 a 2024/25   •   Ciência de Dados, UFRN")
