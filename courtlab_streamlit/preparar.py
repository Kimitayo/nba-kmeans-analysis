"""Atualize as bases compactas do painel depois de executar a seção 5.15 do CP4."""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
U3 = ROOT.parent / "dados" / "u3"
SRC = U3 / "dashboard"
KEY = ["PLAYER_ID", "SEASON"]


def preparar():
    campos = """PLAYER_NAME TEAM_ID TEAM_ABBREVIATION AGE GP MIN PTS ALTURA_CM PESO_KG
    PTS_36 REB_36 AST_36 STL_36 BLK_36 TS_PCT TOV_36 AST_TOV_RATIO NOTA_GERAL
    INDICE_DECISAO SHARE_3PT SHARE_BANDEJAS SHARE_ENTERRADAS SHARE_OUTRAS
    CLUSTER PERFIL COUNTRY DRAFT_YEAR FG3A FG3M""".split()
    j = pd.read_csv(SRC / "jogadores.csv", usecols=KEY + campos)
    m = pd.read_csv(SRC / "matriz_a.csv").set_index(KEY)
    assert m.index.is_unique and not j.duplicated(KEY).any()
    x = m.loc[pd.MultiIndex.from_frame(j[KEY])].to_numpy()
    assert x.shape == (len(j), 9) and np.isfinite(x).all()
    # PCA descritiva no modelo A completo, com o mesmo critério de sinal do CP4.
    centro = x - x.mean(axis=0)
    _, valores, vt = np.linalg.svd(centro, full_matrices=False)
    vt *= np.sign(vt[np.arange(len(vt)), abs(vt).argmax(axis=1)])[:, None]
    j[["PC1", "PC2"]] = centro @ vt[:2].T
    j[[f"X{k}" for k in range(9)]] = x
    j["PPG"] = j.PTS / j.GP
    j["MPG"] = j.MIN / j.GP
    j["TS"] = j.TS_PCT * 100
    j["ID"] = j.index
    j["VARIANCIA"] = (valores[:2] ** 2).sum() / (valores ** 2).sum() * 100

    ar = pd.read_csv(SRC / "arremessos.csv").merge(
        j[KEY + ["ID"]], on=KEY, how="left", validate="many_to_one")
    siglas = j.dropna(subset=["TEAM_ID"]).set_index("TEAM_ID").TEAM_ABBREVIATION.to_dict()
    ar["TIME"] = ar.TEAM_ID.map(siglas)
    ar["VALOR"] = ar.SHOT_TYPE.str[0].astype(int)
    assert not ar[["TIME", "ID"]].isna().any().any()
    assert (ar.ACERTOS <= ar.TENTATIVAS).all()
    assert (ar.VALOR * ar.ACERTOS == ar.PTS_QUADRA).all()
    j["FGA"] = j.ID.map(ar.groupby("ID").TENTATIVAS.sum()).fillna(0).astype(int)
    assert j.FGA.sum() == ar.TENTATIVAS.sum()
    ar = ar[["ID", "TIME", "PERIOD", "ACTION_TYPE", "VALOR", "TENTATIVAS", "ACERTOS", "PTS_QUADRA"]]
    ar = ar.astype({"TIME": "category", "ACTION_TYPE": "category"}).sort_values("ID")
    out = ROOT / "base"
    out.mkdir(exist_ok=True)
    for nome, df in [("jogadores", j), ("arremessos", ar),
                     ("avaliacao", pd.read_csv(U3 / "avaliacao_k_u3.csv")),
                     ("equipes", pd.read_csv(SRC / "indice_equipes.csv"))]:
        df.to_parquet(out / f"{nome}.parquet", compression="zstd", index=False)
    print(j.PLAYER_ID.nunique(), len(j), j.FGA.sum(), ar.loc[ar.PERIOD == 1, "TENTATIVAS"].sum())


if __name__ == "__main__":
    preparar()
