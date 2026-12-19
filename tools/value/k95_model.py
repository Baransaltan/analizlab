#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
k95_model.py — Toplam korner 8.5 / 9.5 / 10.5 ÜST olasılık modeli (maç ÖNCESİ bilgiyle).

Kullanım:
    from k95_model import tahmin
    tahmin("Arsenal", "Chelsea", "İngiltere Premier Lig", "2026-12-20")
    # opsiyonel piyasa bilgisi (açılış 1X2 ve 2.5Üst oranlarından marjsız olasılık) -> daha iyi model:
    tahmin("Arsenal", "Chelsea", "İngiltere Premier Lig", "2026-12-20", p1=.55, px=.25, p2=.20, pu25=.58, hakem="M Oliver")
    # oran verirseniz: tahmin(..., oran=(1.8, 3.6, 4.5, 1.75, 2.05))  (1,X,2, 2.5Ü, 2.5A)

Eğitim:
    python3 k95_model.py --egit        # 2024-25 + 2025-26 ile kurar, ../cikti/k95_model.json yazar

Sızıntı kuralı: bir maçın özellikleri YALNIZ o tarihten (kesin olarak) önceki maçlardan hesaplanır.
Takım istatistikleri, o maçın oynandığı ligin o günkü (son 365 gün) ortalamasına göre SAPMA olarak tutulur
ve küçük örneklerde sıfıra doğru çekilir (shrinkage).
"""
import json, os, sys, math, re
import numpy as np
import pandas as pd
from bisect import bisect_left
from scipy.stats import nbinom, poisson
from scipy.optimize import brentq

KOK = os.environ.get("VALUE_KOK", os.path.dirname(os.path.abspath(__file__)))
LIG_CSV = os.path.join(KOK, "lig.csv")
AVR_JSON = os.path.join(KOK, "avrupa.json")
MODEL_JSON = os.path.join(os.path.dirname(os.path.abspath(__file__)), "k95_model.json")
CHUNK = [8.5, 9.5, 10.5]

# 2024-25 sezonundan alınan sabit önceller (ligin geçmişi yetersizse kullanılır)
PRIOR = dict(kor=9.71, sut=24.48, isut=8.49, faul=24.29)
PRIOR_W = 60          # ligin son 365 gününde <60 maç varsa öncele harmanla
SHRINK = dict(sez=4.0, s2=6.0, l10=4.0, l5=3.0, ven=6.0, kupa=4.0)
MIN_GECMIS = 5        # iki takımın da en az bu kadar önceki lig maçı olmalı


def _gun(t):
    return int(np.datetime64(str(t)[:10], "D").astype(int))


def sezon_baslangic(g):
    """gün-numarasından o sezonun 1 Temmuz başlangıç günü"""
    dt = np.datetime64(int(g), "D").astype("datetime64[D]").astype(object)
    y = dt.year if dt.month >= 7 else dt.year - 1
    return y, _gun(f"{y}-07-01")


# --------------------------------------------------------------------------------------
# Veri yükleme
# --------------------------------------------------------------------------------------
def lig_yukle(path=LIG_CSV):
    d = pd.read_csv(path, low_memory=False)
    d["hakem"] = d["hakem"].astype("string").str.strip()
    d["gun"] = d["tarih"].map(_gun)
    d = d.sort_values(["gun", "ev"]).reset_index(drop=True)
    d["tot"] = d.ev_kor + d.dep_kor
    return d


def avr_yukle(path=AVR_JSON, lig_adlari=None):
    from k95_isim import eslestir
    a = pd.DataFrame(json.load(open(path)))
    a["gun"] = a["t"].map(_gun)
    a["tot"] = a.ev_kor + a.dep_kor
    if lig_adlari is not None:
        a["ev_l"] = a.ev.map(lambda t: eslestir(t, lig_adlari))
        a["dep_l"] = a.dep.map(lambda t: eslestir(t, lig_adlari))
    return a.sort_values("gun").reset_index(drop=True)


# --------------------------------------------------------------------------------------
# Geçmiş (sızıntısız hesap için indeksler)
# --------------------------------------------------------------------------------------
class Gecmis:
    def __init__(self, lig=None, avr=None):
        self.lig = lig if lig is not None else lig_yukle()
        L = self.lig
        self.takimlar = set(L.ev) | set(L.dep)
        self.avr = avr if avr is not None else avr_yukle(lig_adlari=self.takimlar)
        K = L[L.ev_kor.notna() & L.dep_kor.notna()].copy()
        K["sh"] = K.ev_sut + K.dep_sut
        K["sot"] = K.ev_isut + K.dep_isut
        K["fo"] = K.ev_faul + K.dep_faul
        self._lig_idx(K)
        self._takim_olay(K)
        self._avr_idx()
        self._hakem_idx(K)
        self.ligler = set(K.lig)

    # ligin son 365 gün ortalaması (maçtan önce)
    def _lig_idx(self, K):
        self.lg = {}
        for lig, g in K.groupby("lig"):
            g = g.sort_values("gun")
            def cs(x):
                v = np.nan_to_num(x.values.astype(float))
                return np.concatenate([[0], np.cumsum(v)])
            def cn(x):
                return np.concatenate([[0], np.cumsum(x.notna().values.astype(float))])
            self.lg[lig] = dict(gun=g.gun.values, kor=cs(g.tot), korn=cn(g.tot), sh=cs(g.sh), shn=cn(g.sh),
                                sot=cs(g.sot), sotn=cn(g.sot), fo=cs(g.fo), fon=cn(g.fo))
        # tüm ligler birlikte (bilinmeyen lig için)
        g = K.sort_values("gun")
        self.lg["*"] = dict(gun=g.gun.values, kor=np.concatenate([[0], np.cumsum(g.tot.values)]),
                            korn=np.arange(len(g) + 1, dtype=float),
                            sh=np.concatenate([[0], np.cumsum(np.nan_to_num(g.sh.values))]), shn=np.arange(len(g) + 1, dtype=float),
                            sot=np.concatenate([[0], np.cumsum(np.nan_to_num(g.sot.values))]), sotn=np.arange(len(g) + 1, dtype=float),
                            fo=np.concatenate([[0], np.cumsum(np.nan_to_num(g.fo.values))]), fon=np.arange(len(g) + 1, dtype=float))

    def lig_ort(self, lig, gun):
        T = self.lg.get(lig) or self.lg["*"]
        hi = bisect_left(T["gun"], gun)
        lo = bisect_left(T["gun"], gun - 365)
        out = {}
        for k, pk in (("kor", "kor"), ("sh", "sut"), ("sot", "isut"), ("fo", "faul")):
            n = T[k + "n"][hi] - T[k + "n"][lo]
            s = T[k][hi] - T[k][lo]
            out[k] = (s + PRIOR_W * PRIOR[pk]) / (n + PRIOR_W)
        out["n"] = hi - lo
        return out

    def _takim_olay(self, K):
        """her lig maçı için takım-olay satırı; sapmalar = olayın kendi ligine (o günkü) göre"""
        ev = {}
        rows = []
        for r in K.itertuples(index=False):
            m = self.lig_ort(r.lig, r.gun)
            tcd = r.tot - m["kor"]
            shd = (r.sh - m["sh"]) if not math.isnan(r.sh) else 0.0
            sod = (r.sot - m["sot"]) if not math.isnan(r.sot) else 0.0
            fod = (r.fo - m["fo"]) if not math.isnan(r.fo) else 0.0
            for t, home, cf, ca in ((r.ev, 1, r.ev_kor, r.dep_kor), (r.dep, 0, r.dep_kor, r.ev_kor)):
                ev.setdefault(t, []).append((r.gun, home, tcd, shd, sod, fod, cf - m["kor"] / 2, ca - m["kor"] / 2))
        self.tm = {}
        for t, L in ev.items():
            a = np.array(L, dtype=float)
            a = a[np.argsort(a[:, 0], kind="stable")]
            self.tm[t] = dict(gun=a[:, 0], home=a[:, 1], tc=a[:, 2], sh=a[:, 3], sot=a[:, 4], fo=a[:, 5], cf=a[:, 6], ca=a[:, 7])

    def _avr_idx(self):
        A = self.avr[self.avr.tot.notna()]
        self._avr_gun = A.gun.values
        self._avr_cs = np.concatenate([[0], np.cumsum(A.tot.values)])
        # kupa takımları: ESPN adı -> ayrıca lig takımı adına eşleşen için lig adıyla da yaz
        ev = {}
        for r in A.itertuples(index=False):
            dev_ = r.tot  # ham toplam; sapma sonra (kupa ortalamasına göre) hesaplanır
            for t, tl in ((r.ev, getattr(r, "ev_l", None)), (r.dep, getattr(r, "dep_l", None))):
                key = tl if tl else t
                ev.setdefault(key, []).append((r.gun, dev_))
        self.kp = {}
        for t, L in ev.items():
            a = np.array(sorted(L), dtype=float)
            self.kp[t] = dict(gun=a[:, 0], tot=a[:, 1])
        # tüm avrupa maçı günleri (yorgunluk için, tüm olaylar; korner olmasa da)
        self.kp_all = {}
        for r in self.avr.itertuples(index=False):
            for t, tl in ((r.ev, getattr(r, "ev_l", None)), (r.dep, getattr(r, "dep_l", None))):
                key = tl if tl else t
                self.kp_all.setdefault(key, []).append(r.gun)
        self.kp_all = {k: np.array(sorted(v)) for k, v in self.kp_all.items()}

    def kupa_ort(self, gun):
        hi = bisect_left(self._avr_gun, gun)
        return (self._avr_cs[hi] + 20 * 10.0) / (hi + 20)

    def _hakem_idx(self, K):
        self.hk = {}
        for r in K[K.hakem.notna()].itertuples(index=False):
            m = self.lig_ort(r.lig, r.gun)
            self.hk.setdefault(r.hakem, []).append((r.gun, r.tot - m["kor"]))
        self.hk = {k: np.array(sorted(v), dtype=float) for k, v in self.hk.items()}

    # ---- pencere yardımcıları
    def _pencere(self, takim, gun):
        T = self.tm.get(takim)
        if T is None:
            return None, 0
        hi = bisect_left(T["gun"], gun)
        return T, hi

    def takim_ozet(self, takim, gun):
        """takımın o güne kadarki pencere sapmaları: dict[pencere][metrik] ve n"""
        T, hi = self._pencere(takim, gun)
        out = {"n": 0}
        if T is None or hi == 0:
            return out
        out["n"] = hi
        y, s0 = sezon_baslangic(gun)
        y2, s02 = y - 1, _gun(f"{y-1}-07-01")
        lo_sez = bisect_left(T["gun"], s0)
        lo_s2 = bisect_left(T["gun"], s02)
        pen = {"sez": (lo_sez, hi), "s2": (lo_s2, hi), "l10": (max(0, hi - 10), hi), "l5": (max(0, hi - 5), hi)}
        for w, (lo, h) in pen.items():
            n = h - lo
            k = SHRINK[w]
            out[w + "_n"] = n
            for m in ("tc", "sh", "sot", "fo", "cf", "ca"):
                out[f"{w}_{m}"] = float(T[m][lo:h].sum() / (n + k)) if n > 0 else 0.0
        # evde/deplasmanda ayrımı (son 2 sezon)
        sl = slice(lo_s2, hi)
        for v, nm in ((1, "ev"), (0, "dep")):
            msk = T["home"][sl] == v
            n = int(msk.sum())
            out[f"ven{nm}_n"] = n
            for m in ("tc", "cf", "ca"):
                out[f"ven{nm}_{m}"] = float(T[m][sl][msk].sum() / (n + SHRINK["ven"])) if n else 0.0
        out["son_gun"] = float(T["gun"][hi - 1])
        return out

    def kupa_ozet(self, takim, gun):
        T = self.kp.get(takim)
        if T is None:
            return 0.0, 0
        hi = bisect_left(T["gun"], gun)
        lo = max(0, hi - 8)
        lo2 = bisect_left(T["gun"], gun - 400)
        lo = max(lo, lo2)
        n = hi - lo
        if n <= 0:
            return 0.0, 0
        mu = self.kupa_ort(gun)
        return float((T["tot"][lo:hi] - mu).sum() / (n + SHRINK["kupa"])), n

    def hakem_dev(self, hakem, gun):
        if hakem is None or (isinstance(hakem, float) and math.isnan(hakem)) or hakem not in self.hk:
            return 0.0, 0
        a = self.hk[hakem]
        hi = bisect_left(a[:, 0], gun)
        if hi < 3:
            return 0.0, hi
        return float(a[:hi, 1].sum() / (hi + 10.0)), hi

    def son_olay_gun(self, takim, gun):
        """lig veya kupa — maçtan önceki son maç günü"""
        c = []
        T = self.tm.get(takim)
        if T is not None:
            hi = bisect_left(T["gun"], gun)
            if hi: c.append(T["gun"][hi - 1])
        A = self.kp_all.get(takim)
        if A is not None:
            hi = bisect_left(A, gun)
            if hi: c.append(A[hi - 1])
        return max(c) if c else None


# --------------------------------------------------------------------------------------
# Özellikler
# --------------------------------------------------------------------------------------
def xg_from_pu25(p):
    """P(Poisson(lam) >= 3) = p  -> lam  (maç başı toplam gol beklentisi)"""
    p = min(max(p, 0.05), 0.95)
    return brentq(lambda l: 1 - poisson.cdf(2, l) - p, 0.3, 8.0)


def novig(o1, ox, o2):
    s = 1 / o1 + 1 / ox + 1 / o2
    return (1 / o1) / s, (1 / ox) / s, (1 / o2) / s


FEATS_A = ["lg_kor", "E_sez", "E_s2", "E_l10", "E_l5", "E_ven", "SH_s2", "SH_l10", "SOT_s2", "FO_s2",
           "kupa", "hakem", "dinlenme_min", "avr_yorgun", "hafta_sonu", "kis", "sezon_sonu"]
FEATS_M = ["fav", "p1m2", "pdraw", "xg"]
FEATS_B = FEATS_A + FEATS_M


def ozellik(g, ev, dep, lig, tarih, p1=None, px=None, p2=None, pu25=None, hakem=None, saat=None):
    gun = _gun(tarih)
    m = g.lig_ort(lig, gun)
    lgk = m["kor"]
    h = g.takim_ozet(ev, gun)
    a = g.takim_ozet(dep, gun)
    f = {"n_ev": h["n"], "n_dep": a["n"], "lg_kor": lgk}
    g0 = lambda d, k: d.get(k, 0.0)
    for w in ("sez", "s2", "l10", "l5"):
        f[f"E_{w}"] = lgk + g0(h, f"{w}_tc") + g0(a, f"{w}_tc")
    f["E_ven"] = lgk + g0(h, "venev_tc") + g0(a, "vendep_tc")
    # ev/deplasman korner beklentisi sapması (hücum x savunma): ev = ev takımı attığı + deplasmanın yediği
    for w in ("sez", "s2", "l10", "l5"):
        f[f"HK_{w}"] = g0(h, f"{w}_cf") + g0(a, f"{w}_ca")
        f[f"DK_{w}"] = g0(a, f"{w}_cf") + g0(h, f"{w}_ca")
    f["HK_ven"] = g0(h, "venev_cf") + g0(a, "vendep_ca")
    f["DK_ven"] = g0(a, "vendep_cf") + g0(h, "venev_ca")
    f["hf_ev_s2"] = g0(h, "s2_tc")
    f["hf_dep_s2"] = g0(a, "s2_tc")
    f["SH_s2"] = g0(h, "s2_sh") + g0(a, "s2_sh")
    f["SH_l10"] = g0(h, "l10_sh") + g0(a, "l10_sh")
    f["SOT_s2"] = g0(h, "s2_sot") + g0(a, "s2_sot")
    f["FO_s2"] = g0(h, "s2_fo") + g0(a, "s2_fo")
    k1, kn1 = g.kupa_ozet(ev, gun)
    k2, kn2 = g.kupa_ozet(dep, gun)
    f["kupa"] = k1 + k2
    f["hakem"], f["hakem_n"] = g.hakem_dev(hakem, gun)
    r = []
    for t in (ev, dep):
        s = g.son_olay_gun(t, gun)
        r.append(min(gun - s, 10) if s is not None else 10)
    f["dinlenme_min"] = min(r)
    yorg = 0
    for t in (ev, dep):
        A = g.kp_all.get(t)
        if A is not None:
            hi = bisect_left(A, gun)
            lo = bisect_left(A, gun - 4)
            yorg += int(hi > lo)
    f["avr_yorgun"] = yorg
    dt = np.datetime64(gun, "D").astype(object)
    f["hafta_sonu"] = int(dt.weekday() >= 5)
    f["kis"] = int(dt.month in (12, 1, 2))
    f["sezon_sonu"] = int(dt.month in (4, 5))
    f["ay"] = dt.month
    if p1 is not None and p2 is not None:
        px = px if px is not None else 1 - p1 - p2
        f["fav"] = max(p1, p2)
        f["p1m2"] = p1 - p2
        f["pdraw"] = min(max(px, 0.15), 0.35)
        f["xg"] = xg_from_pu25(pu25) if pu25 is not None else 2.7
        f["piyasa_var"] = 1
    else:
        f["piyasa_var"] = 0
    return f


def satir_ozellikleri(g, df, acilis=True):
    """DataFrame (lig.csv satırları; ev,dep,lig,tarih,[ac_*], hakem) için özellik matrisi"""
    rows = []
    for r in df.itertuples(index=False):
        o1, ox, o2, ou, oa = ((r.ac_1, r.ac_x, r.ac_2, r.ac_u25, r.ac_a25) if acilis else (r.ka_1, r.ka_x, r.ka_2, r.ka_u25, r.ka_a25))
        if any(pd.isna(x) for x in (o1, ox, o2)):
            o1, ox, o2, ou, oa = r.ka_1, r.ka_x, r.ka_2, r.ka_u25, r.ka_a25
        p1 = px = p2 = pu = None
        if not any(pd.isna(x) for x in (o1, ox, o2)):
            p1, px, p2 = novig(o1, ox, o2)
        if not (pd.isna(ou) or pd.isna(oa)):
            pu = (1 / ou) / (1 / ou + 1 / oa)
        hk = r.hakem if not pd.isna(r.hakem) else None
        f = ozellik(g, r.ev, r.dep, r.lig, r.tarih, p1, px, p2, pu, hk)
        f["ah"] = abs(r.ah_cizgi) if not pd.isna(r.ah_cizgi) else np.nan
        rows.append(f)
    return pd.DataFrame(rows, index=df.index)


# --------------------------------------------------------------------------------------
# Model (lojistik + Poisson/NB), saf numpy/sklearn; JSON'a yazılabilir
# --------------------------------------------------------------------------------------
def _fit_logit(X, y, C):
    from sklearn.linear_model import LogisticRegression
    m = LogisticRegression(C=C, max_iter=2000)
    m.fit(X, y)
    return m


def egit_model(Xdf, tot, feats, C=0.1, alpha_reg=1.0):
    """Xdf: özellik DF (eğitim), tot: toplam korner. Dönen dict JSON'a yazılabilir."""
    from sklearn.linear_model import PoissonRegressor
    X = Xdf[feats].astype(float).values
    mu, sd = X.mean(0), X.std(0) + 1e-9
    Z = (X - mu) / sd
    out = dict(feats=feats, mu=mu.tolist(), sd=sd.tolist(), C=C, hatlar={})
    for L in CHUNK:
        y = (tot > L).astype(int)
        m = _fit_logit(Z, y, C)
        out["hatlar"][str(L)] = dict(coef=m.coef_[0].tolist(), b=float(m.intercept_[0]))
    pr = PoissonRegressor(alpha=alpha_reg / len(Z) * 10, max_iter=1000).fit(Z, tot)
    mu_hat = pr.predict(Z)
    a = max(1e-6, float(np.sum((tot - mu_hat) ** 2 - mu_hat) / np.sum(mu_hat ** 2)))
    out["nb"] = dict(coef=pr.coef_.tolist(), b=float(pr.intercept_), alpha=a)
    return out


def tahmin_matris(M, Xdf):
    Z = (Xdf[M["feats"]].astype(float).values - np.array(M["mu"])) / np.array(M["sd"])
    out = {}
    for L in CHUNK:
        h = M["hatlar"][str(L)]
        out[f"lojit_{L}"] = 1 / (1 + np.exp(-(Z @ np.array(h["coef"]) + h["b"])))
    nb = M["nb"]
    mu = np.exp(Z @ np.array(nb["coef"]) + nb["b"])
    out["E_kor"] = mu
    n = 1 / nb["alpha"]
    for L in CHUNK:
        out[f"nb_{L}"] = nbinom.sf(int(L), n, n / (n + mu))
    return out


# --------------------------------------------------------------------------------------
# Dışa açık fonksiyon
# --------------------------------------------------------------------------------------
_G = None
_M = None


def tahmin(ev, dep, lig, tarih, p1=None, px=None, p2=None, pu25=None, oran=None, hakem=None):
    """ev, dep, lig (lig.csv'deki ad), tarih 'YYYY-MM-DD' -> 8.5/9.5/10.5 Üst olasılığı ve beklenen korner.
    p1,px,p2 (marjsız açılış 1X2) ve pu25 (marjsız 2.5 Üst olasılığı) verilirse piyasalı model (B) kullanılır;
    yoksa yalnız takım geçmişi modeli (A). oran=(o1,ox,o2,ou25,oa25) de verilebilir."""
    global _G, _M
    if _G is None:
        _G = Gecmis()
    if _M is None:
        _M = json.load(open(MODEL_JSON))
    if oran is not None:
        p1, px, p2 = novig(*oran[:3])
        if len(oran) >= 5:
            pu25 = (1 / oran[3]) / (1 / oran[3] + 1 / oran[4])
    f = ozellik(_G, ev, dep, lig, tarih, p1, px, p2, pu25, hakem)
    kod = "B" if f["piyasa_var"] else "A"
    M = _M["B" if kod == "B" else "A"]
    X = pd.DataFrame([f])
    p = tahmin_matris(M, X)
    ok = min(f["n_ev"], f["n_dep"]) >= MIN_GECMIS
    res = {"model": kod, "beklenen_korner": float(p["E_kor"][0]),
           "gecmis_yeterli": bool(ok), "n_ev": f["n_ev"], "n_dep": f["n_dep"]}
    for L in CHUNK:
        res[f"P_{L}_ust"] = float(p[f"lojit_{L}"][0])
        res[f"P_{L}_ust_nb"] = float(p[f"nb_{L}"][0])
    if not ok:
        res["uyari"] = "takımlardan biri <5 önceki lig maçına sahip; tahmin güvenilmez"
    return res


# --------------------------------------------------------------------------------------
def egit_ve_kaydet(C_a=0.01, C_b=0.01, cikti=MODEL_JSON):
    """2024-25 + 2025-26 ile eğitir (2026-27 test için dokunulmaz)."""
    g = Gecmis()
    L = g.lig
    tr = L[L.ev_kor.notna() & L.sezon.isin(["2024-25", "2025-26"])]
    X = satir_ozellikleri(g, tr)
    ok = (X.n_ev >= MIN_GECMIS) & (X.n_dep >= MIN_GECMIS)
    X = X[ok]
    tot = tr.loc[X.index, "tot"].values
    X["piyasa_var"] = X["piyasa_var"].fillna(0)
    Xb = X[X.piyasa_var == 1]
    tb = tr.loc[Xb.index, "tot"].values
    M = {"A": egit_model(X, tot, FEATS_A, C_a), "B": egit_model(Xb, tb, FEATS_B, C_b),
         "meta": {"egitim": "2024-25+2025-26", "n_A": int(len(X)), "n_B": int(len(Xb)), "min_gecmis": MIN_GECMIS}}
    os.makedirs(os.path.dirname(cikti), exist_ok=True)
    json.dump(M, open(cikti, "w"), ensure_ascii=False, indent=1)
    return M


if __name__ == "__main__":
    if "--egit" in sys.argv:
        M = egit_ve_kaydet()
        print("kaydedildi", MODEL_JSON, M["meta"])
    else:
        print(__doc__)
