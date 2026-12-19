"""v25 — yarınki maçlara uygulanabilir 'value adayı mı?' fonksiyonu + eğitim/test.

Kullanım (örnek):
    from v25_kural import v25_degerlendir
    ev  = [{"gf":2,"ga":1}, {"gf":0,"ga":0}, ...]   # eski -> yeni, en az 5 maç (son 10 kullanılır)
    dep = [{"gf":1,"ga":3}, ...]
    v25_degerlendir(iddaa_ust=1.85, iddaa_alt=1.85, ev_gecmis=ev, dep_gecmis=dep, iddaa_kg_var=1.80, lig_ust_orani=0.52)

DÜRÜST UYARI: Bu çalışmada iddaa oranlarıyla (Bet365 x0.88) test sezonunda kâr eden hiçbir kural bulunamadı.
Fonksiyon bu yüzden 'VALUE' etiketini yalnızca model p x iddaa oranı > 1 olduğunda verir (testte hiç oluşmadı);
'İZLE' etiketi ise kâr vaadi değil, 'model piyasadan belirgin yüksek bulduğu' işaretidir.

Çalıştırınca (python3 v25_kural.py) modeli 2024-25+2025-26 ile eğitir, 2026-27'de sınar ve katsayıları
/home/claude/korner/cikti/v25_model.json dosyasına yazar.
"""
import json, os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

MODEL_YOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "v25_model.json")
IDDAA_MARJ = 1.206      # iddaa_db: 1/Üst + 1/Alt ortalaması (≈ %83 ödeme); Alt oranı verilmezse kullanılır
IDDAA_CARPAN = 0.88     # Bet365 -> iddaa
FEATS_UST = ["logit_p", "beklenen_gol", "ust10_ort", "kgv10_ort", "lig_ust"]
FEATS_KG = ["logit_pu", "kgv10_ort", "beklenen_gol", "fav"]
EDGE_IZLE = 0.03
LIG_UST_VARSAYILAN = 0.515


def _ort(x):
    return sum(x) / len(x)


def _gecmis_ozet(g):
    """g: eski->yeni dict listesi {gf, ga}. Son 10 maç, en az 5 gerekir."""
    g = g[-10:]
    if len(g) < 5:
        return None
    gf = _ort([m["gf"] for m in g]); ga = _ort([m["ga"] for m in g])
    ust = _ort([1.0 if m["gf"] + m["ga"] >= 3 else 0.0 for m in g])
    kg = _ort([1.0 if (m["gf"] > 0 and m["ga"] > 0) else 0.0 for m in g])
    return dict(gf=gf, ga=ga, ust=ust, kg=kg, n=len(g))


def _lojistik(katsayi, x):
    z = katsayi["b0"] + sum(katsayi["w"][k] * (x[k] - katsayi["mu"][k]) / katsayi["sd"][k] for k in katsayi["w"])
    return 1 / (1 + math.exp(-z))


def _model():
    with open(MODEL_YOL) as f:
        return json.load(f)


def v25_degerlendir(iddaa_ust, ev_gecmis, dep_gecmis, iddaa_alt=None, iddaa_kg_var=None, lig_ust_orani=None, fav_olasilik=None):
    """Girdi: iddaa 2.5 Üst oranı (+ varsa Alt oranı), iki takımın son maçları ({gf,ga} listesi, eski->yeni).
    Çıktı: dict(deger_adayi: 'VALUE'|'İZLE'|'HAYIR', p_model, p_piyasa, edge, model_ev, gerekce[...])"""
    M = _model()
    gerekce = []
    h, a = _gecmis_ozet(ev_gecmis), _gecmis_ozet(dep_gecmis)
    if h is None or a is None:
        return dict(deger_adayi="HAYIR", p_model=None, p_piyasa=None, edge=None, model_ev=None,
                    gerekce=["Her takım için en az 5 geçmiş maç gerekli; karar verilemez."])
    # piyasa olasılığı (marjsız)
    if iddaa_alt:
        p_piy = (1 / iddaa_ust) / (1 / iddaa_ust + 1 / iddaa_alt)
        gerekce.append(f"Piyasa marjsız Üst olasılığı {p_piy:.3f} (Üst+Alt oranından).")
    else:
        p_piy = (1 / iddaa_ust) / IDDAA_MARJ
        gerekce.append(f"Alt oranı verilmedi: marjsız olasılık yaklaşık {p_piy:.3f} (iddaa ortalama marjı {IDDAA_MARJ} ile; kaba).")
    x = dict(logit_p=math.log(p_piy / (1 - p_piy)),
             beklenen_gol=(h["gf"] + a["ga"]) / 2 + (a["gf"] + h["ga"]) / 2,
             ust10_ort=(h["ust"] + a["ust"]) / 2, kgv10_ort=(h["kg"] + a["kg"]) / 2,
             lig_ust=lig_ust_orani if lig_ust_orani is not None else LIG_UST_VARSAYILAN)
    p_m = _lojistik(M["ust"], x)
    edge = p_m - p_piy
    ev = p_m * iddaa_ust - 1
    gerekce.append(f"Model Üst olasılığı {p_m:.3f}; piyasadan fark {edge:+.3f}. Beklenen gol {x['beklenen_gol']:.2f}, "
                   f"son10 Üst oranı {x['ust10_ort']:.2f}, KG Var oranı {x['kgv10_ort']:.2f}.")
    gerekce.append(f"iddaa oranıyla model beklenen getirisi {ev:+.1%} (kâr için > 0 gerekir; iddaa marjı ~%17 olduğundan nadiren olur).")
    if iddaa_ust < 1.60:
        etiket = "HAYIR"; gerekce.append("iddaa Üst oranı 1.60'ın altında: kapsam dışı.")
    elif ev > 0.0 and edge >= EDGE_IZLE:
        etiket = "VALUE"; gerekce.append("Model p x iddaa oranı > 1 ve fark >= %3: VALUE (test sezonunda bu koşul hiç oluşmadı, güvenme).")
    elif edge >= EDGE_IZLE:
        etiket = "İZLE"; gerekce.append(f"Model piyasadan >= {EDGE_IZLE:.0%} yüksek ama iddaa marjı farkı kapatmıyor: yalnız izleme; test ROI'si iddaa'da eksi.")
    else:
        etiket = "HAYIR"; gerekce.append("Model piyasadan belirgin yüksek bulmuyor.")
    out = dict(deger_adayi=etiket, p_model=round(p_m, 4), p_piyasa=round(p_piy, 4), edge=round(edge, 4), model_ev=round(ev, 4),
               adil_oran=round(1 / p_m, 3), gerekce=gerekce)
    # KG Var (bilgi amaçlı; piyasa karşılaştırması test edilemedi)
    xk = dict(logit_pu=x["logit_p"], kgv10_ort=x["kgv10_ort"], beklenen_gol=x["beklenen_gol"],
              fav=fav_olasilik if fav_olasilik is not None else 0.50)
    pk = _lojistik(M["kg"], xk)
    out["kg_var"] = dict(p_model=round(pk, 4), adil_oran=round(1 / pk, 3),
                         not_="KG oranına karşı test edilemedi (football-data'da KG oranı yok); iddaa_db'de 1.60+ KG Var ROI'si negatif.")
    if iddaa_kg_var:
        out["kg_var"]["model_ev"] = round(pk * iddaa_kg_var - 1, 4)
    return out


# ------------------------------------------------------------------ eğitim / test
def egit():
    import numpy as np, pandas as pd
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import log_loss
    from v25_veri import yukle, ozellik_ekle, TRAIN, getiri, ozet, IDDAA_CARPAN as C
    d = ozellik_ekle(yukle())
    d = d[d.gecmis_ok & d.lig_ust.notna() & d.p_u_ac.notna() & d.fav.notna() & d.kgv10_ort.notna() & d.ust10_ort.notna()].copy()
    d["logit_p"] = np.log(d.p_u_ac / (1 - d.p_u_ac))
    d["logit_pu"] = d.logit_p
    d["egitim"] = d.sezon.isin(TRAIN)
    tr, te = d[d.egitim], d[~d.egitim]

    def fit(feats, y):
        mu = tr[feats].mean(); sd = tr[feats].std()
        m = LogisticRegression(C=0.5, max_iter=2000).fit(((tr[feats] - mu) / sd), tr[y])
        return m, dict(b0=float(m.intercept_[0]), w={f: float(c) for f, c in zip(feats, m.coef_[0])},
                       mu={f: float(mu[f]) for f in feats}, sd={f: float(sd[f]) for f in feats})
    mu_, ku = fit(FEATS_UST, "ust")
    mk_, kk = fit(FEATS_KG, "kgv")
    json.dump(dict(ust=ku, kg=kk), open(MODEL_YOL, "w"), ensure_ascii=False, indent=1)
    rap = {}
    p = mu_.predict_proba((te[FEATS_UST] - tr[FEATS_UST].mean()) / tr[FEATS_UST].std())[:, 1]
    te = te.assign(p_model=p, edge=p - te.p_u_ac)
    rap["ust_logloss_model"] = float(log_loss(te.ust, p)); rap["ust_logloss_piyasa"] = float(log_loss(te.ust, te.p_u_ac))
    pk = mk_.predict_proba((te[FEATS_KG] - tr[FEATS_KG].mean()) / tr[FEATS_KG].std())[:, 1]
    rap["kg_logloss_model"] = float(log_loss(te.kgv, pk)); rap["kg_logloss_sabit_oran"] = float(log_loss(te.kgv, np.full(len(te), tr.kgv.mean())))
    ptr = mu_.predict_proba((tr[FEATS_UST] - tr[FEATS_UST].mean()) / tr[FEATS_UST].std())[:, 1]
    tr = tr.assign(p_model=ptr, edge=ptr - tr.p_u_ac)
    rows = []
    for tag, df in [("egitim(iyimser)", tr), ("test 2026-27", te)]:
        for lab, sel in [("Bet365>1.60: hepsi", df.ac_u25 > 1.60),
                         ("Bet365>1.60 & edge>=0.03", (df.ac_u25 > 1.60) & (df.edge >= 0.03)),
                         ("iddaa-karşılığı>=1.60 (Bet365>1.818): hepsi", df.ac_u25 > 1.818),
                         ("iddaa-karşılığı>=1.60 & edge>=0.03 (=İZLE)", (df.ac_u25 > 1.818) & (df.edge >= 0.03)),
                         ("iddaa-karşılığı>=1.60 & edge>=0.03 & model EV(iddaa)>0 (=VALUE)", (df.ac_u25 > 1.818) & (df.edge >= 0.03) & (df.p_model * df.ac_u25 * C > 1))]:
            s = df[sel]
            r = ozet(s) if len(s) else dict(n=0)
            r.update(donem=tag, secim=lab); rows.append(r)
    rap["secimler"] = rows
    rap["katsayi_ust"] = ku["w"]; rap["katsayi_kg"] = kk["w"]
    return rap


if __name__ == "__main__":
    import pandas as pd
    pd.set_option("display.width", 250)
    r = egit()
    print({k: v for k, v in r.items() if k != "secimler"})
    print(pd.DataFrame(r["secimler"])[["donem", "secim", "n", "tutma", "ima_ac", "roi_ac", "roi_ka", "roi_iddaa", "se"]].round(3).to_string())
    json.dump(r, open("/tmp/v25_kural_rap.json", "w"), ensure_ascii=False, default=float)
    # örnek çağrı
    ev = [{"gf": 2, "ga": 1}, {"gf": 3, "ga": 2}, {"gf": 1, "ga": 1}, {"gf": 2, "ga": 2}, {"gf": 0, "ga": 3}, {"gf": 2, "ga": 0}]
    dep = [{"gf": 1, "ga": 2}, {"gf": 2, "ga": 2}, {"gf": 3, "ga": 1}, {"gf": 0, "ga": 1}, {"gf": 1, "ga": 3}, {"gf": 2, "ga": 1}]
    print(json.dumps(v25_degerlendir(1.85, ev, dep, iddaa_alt=1.85, iddaa_kg_var=1.80, lig_ust_orani=0.53), ensure_ascii=False, indent=1))
