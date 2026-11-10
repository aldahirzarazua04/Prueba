"""Reproduce la metodologia del notebook (Parte A clustering, Parte B clasificacion)
y exporta window.DANU en un .js compacto para los dashboards.
Uso: python generar_datos.py [csv] [salida_js]"""
import sys, os, json, datetime
import numpy as np, pandas as pd
import sklearn
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import (silhouette_score, silhouette_samples, calinski_harabasz_score,
    davies_bouldin_score, adjusted_rand_score, accuracy_score, precision_score, recall_score,
    f1_score, roc_auc_score, confusion_matrix)
from sklearn.neural_network import MLPClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from scipy.cluster.hierarchy import linkage, fcluster

HERE = os.path.dirname(os.path.abspath(__file__))
CSV = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "data_DanuStore_Equipo6_Mensual.csv")
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "..", "data", "danustore_data.js")
RS = 42
NIVELES = ["Bajo", "Medio", "Alto", "Crítico"]
MESES = ["January","February","March","April","May","June","July","August","September","October","November","December"]

raw = pd.read_csv(CSV)
print("sklearn", sklearn.__version__, "| filas", len(raw))
regions = sorted(raw.region.unique())
cats = sorted(raw.category.unique())
sub = raw[["category", "subcategory"]].drop_duplicates()
sub["c"] = sub.category.map({c: i for i, c in enumerate(cats)})
sub = sub.sort_values(["c", "subcategory"]).reset_index(drop=True)
subcats = [{"n": r.subcategory, "c": int(r.c)} for r in sub.itertuples()]
sidx = {r.subcategory: i for i, r in enumerate(sub.itertuples())}
ridx = {r: i for i, r in enumerate(regions)}
prods = raw.groupby("product_id").agg(n=("product_name", "first"), s=("subcategory", "first"), p=("static_price", "first")).reset_index().sort_values("product_id")
products = [{"id": int(r.product_id), "n": r.n, "s": sidx[r.s], "p": float(r.p)} for r in prods.itertuples()]

# ---------------- Parte A ----------------
df = raw.groupby(['product_id', 'region', 'product_name', 'category', 'subcategory']).agg(
    venta_prom=('units_sold', 'mean'), venta_std=('units_sold', 'std'), esperado_prom=('units_expected', 'mean'),
    stock_prom=('stock', 'mean'), cumplimiento_prom=('Cumplimiento_Venta_Esperada', 'mean'),
    cobertura_prom=('Dias_Cobertura_Inventario', 'mean'), precio=('static_price', 'first'),
    monto_prom=('sales_amount', 'mean')).reset_index()
df['cv_ventas'] = df.venta_std / df.venta_prom
df['log_cobertura'] = np.log(df.cobertura_prom); df['log_stock'] = np.log(df.stock_prom)
variables = ['log_cobertura', 'precio', 'log_stock']
scaler = StandardScaler(); X = scaler.fit_transform(df[variables])
print("producto-region:", len(df))

aj_km = {'K-means A': ('k-means++', 10), 'K-means B': ('random', 20), 'K-means C': ('k-means++', 50)}
aj_je = {'Jerárquico A': ('ward', 'euclidean'), 'Jerárquico B': ('average', 'cityblock'), 'Jerárquico C': ('complete', 'cosine')}
curvas, comp = {}, []
def met(lab):
    return dict(sil=silhouette_score(X, lab), ch=calinski_harabasz_score(X, lab), db=davies_bouldin_score(X, lab), min=int(np.bincount(lab).min()))
for nom, (ini, ni) in aj_km.items():
    sil, wc = [], []
    for k in range(2, 11):
        km = KMeans(n_clusters=k, init=ini, n_init=ni, random_state=123); lab = km.fit_predict(X)
        sil.append(round(float(silhouette_score(X, lab)), 4)); wc.append(round(float(km.inertia_), 2))
        if k == 3: comp.append({"ajuste": nom, "modelo": "K-means", **met(lab)})
    curvas[nom] = {"sil": sil, "wcss": wc}
for nom, (me, mt) in aj_je.items():
    Z = linkage(X, method=me, metric=mt); sil = []
    for k in range(2, 11):
        lab = fcluster(Z, t=k, criterion='maxclust'); sil.append(round(float(silhouette_score(X, lab)), 4))
        if k == 3: comp.append({"ajuste": nom, "modelo": "Jerárquico", **{**met(lab), "min": int(np.bincount(lab)[1:].min())}})
    curvas[nom] = {"sil": sil}
for c in comp:
    c["sil"] = round(float(c["sil"]), 4); c["ch"] = round(float(c["ch"]), 1); c["db"] = round(float(c["db"]), 4)
Zw = linkage(X, method='ward', metric='euclidean')
jer = fcluster(Zw, t=3, criterion='maxclust')
kmf = KMeans(n_clusters=3, init='k-means++', n_init=50, random_state=123)
lab0 = kmf.fit_predict(X)
ari = round(float(adjusted_rand_score(lab0, jer)), 3)
orden = df.assign(c=lab0).groupby('c').cobertura_prom.mean().sort_values().index.tolist()
remap = {v: n for n, v in enumerate(orden)}
df['cluster'] = pd.Series(lab0).map(remap).values
df['silhouette'] = silhouette_samples(X, df.cluster)
pca = PCA(n_components=2); sc = pca.fit_transform(X)
cen_sc = scaler.inverse_transform(kmf.cluster_centers_); cen_pca = pca.transform(kmf.cluster_centers_)
df['dinero'] = (df.stock_prom - df.venta_prom).clip(lower=0) * df.precio
sizes = df.cluster.value_counts().sort_index().tolist()
dinero = (df.groupby('cluster').dinero.sum()).tolist()
sil_c = [c for c in comp if c["ajuste"] == "K-means C"][0]
print("tamanos cluster:", sizes, "| esperado 322/169/419")
print("K-means C k=3: sil %.4f CH %.1f DB %.4f (esperado 0.352 / 528.9 / 1.027)" % (sil_c["sil"], sil_c["ch"], sil_c["db"]))
print("dinero detenido (M):", [round(x / 1e6, 2) for x in dinero], "| esperado 31.05 / 33.15 / 25.37")
print("ARI kmeans C vs jerarquico A:", ari)
clu_cent = []
for old in orden:
    n = remap[old]
    clu_cent.append({"cobertura": round(float(np.exp(cen_sc[old, 0])), 1), "precio": round(float(cen_sc[old, 1]), 2),
                     "stock": round(float(np.exp(cen_sc[old, 2])), 1), "pc1": round(float(cen_pca[old, 0]), 3),
                     "pc2": round(float(cen_pca[old, 1]), 3), "n": int(sizes[n])})
pr = [[int(r.product_id), ridx[r.region], int(r.cluster), round(float(r.cobertura_prom), 1), round(float(r.stock_prom), 1),
       round(float(r.venta_prom), 1), round(float(r.cumplimiento_prom), 2), round(float(r.cv_ventas), 3),
       round(float(sc[i, 0]), 3), round(float(sc[i, 1]), 3), round(float(r.silhouette), 3), int(round(r.dinero))]
      for i, r in enumerate(df.itertuples())]
comps = pca.components_
clu = {"nombres": ["Baja rotación", "Sobrestock (precio alto)", "Sobrestock severo"],
       "acciones": ["Venta cruzada y frenar nuevas compras", "Descuentos dirigidos y traspaso a las zonas metropolitanas", "Liquidación y dejar de surtir"],
       "centroides": clu_cent,
       "loadings": {"log_cobertura": [round(float(comps[0, 0]), 3), round(float(comps[1, 0]), 3)],
                    "precio": [round(float(comps[0, 1]), 3), round(float(comps[1, 1]), 3)],
                    "log_stock": [round(float(comps[0, 2]), 3), round(float(comps[1, 2]), 3)]},
       "var_pca": [round(float(v), 4) for v in pca.explained_variance_ratio_],
       "curvas": curvas, "comparacion_k3": comp, "ari_kmeans_jer": ari}

# ---------------- Parte B ----------------
d0 = raw.copy()
d0["meses_inv"] = d0.Dias_Cobertura_Inventario / 30.4
cortes = d0.meses_inv.quantile([.25, .5, .75]).values
print("cortes:", np.round(cortes, 2), "| esperado ~5.4, 8.8, 12.6")
bins = [-np.inf, *cortes, np.inf]
d0["nivel"] = pd.cut(d0.meses_inv, bins, labels=False).astype(int)
d0["mes"] = d0.month.map({m: i for i, m in enumerate(MESES, 1)})
d0["t"] = (d0.year - 2024) * 12 + d0.mes
d0 = d0.sort_values(["region", "product_id", "t"]).reset_index(drop=True)
g = d0.groupby(["region", "product_id"]).meses_inv
d0["trim"] = pd.concat([g.shift(-h) for h in (1, 2, 3)], axis=1).mean(axis=1, skipna=False)
d0["nivel_obj"] = pd.cut(d0.trim, bins, labels=False)
d = d0.dropna(subset=["nivel_obj"]).copy(); d["nivel_obj"] = d.nivel_obj.astype(int)
print("filas de modelado:", len(d), "| esperado 19110")
NUM = ["units_expected", "percentage", "static_price", "mes"]; CAT = ["region", "subcategory"]
Xall = pd.get_dummies(d0[NUM + CAT], columns=CAT, drop_first=True).astype(float)
Xm = Xall.loc[d.index]; y = d.nivel_obj
Xtr, Xte, ytr, yte = train_test_split(Xm, y, test_size=0.30, random_state=RS, stratify=y)
mlp = Pipeline([("scaler", StandardScaler()), ("mlp", MLPClassifier(hidden_layer_sizes=(64,), alpha=1e-3, learning_rate_init=1e-3,
      activation="relu", solver="adam", max_iter=500, early_stopping=True, validation_fraction=0.1, n_iter_no_change=10, random_state=RS))])
tree = DecisionTreeClassifier(criterion="entropy", max_depth=12, min_samples_leaf=25, random_state=RS)
mlp.fit(Xtr, ytr); tree.fit(Xtr, ytr)

def evalm(m):
    p = m.predict(Xte); pr_ = m.predict_proba(Xte)
    return dict(accuracy=accuracy_score(yte, p), precision=precision_score(yte, p, average="macro"),
                recall=recall_score(yte, p, average="macro"), f1=f1_score(yte, p, average="macro"),
                auc=roc_auc_score(yte, pr_, multi_class="ovr", average="macro"),
                pm1=float(np.mean(np.abs(yte.values - p) <= 1)), f1_train=f1_score(ytr, m.predict(Xtr), average="macro")), p
mm, pm = evalm(mlp); mt, pt = evalm(tree)
r4 = lambda dct: {k: round(float(v), 4) for k, v in dct.items()}
print("MLP 70/30:", r4(mm), "| esperado acc 0.8158 F1 0.8179 AUC 0.9554")
print("Arbol 70/30:", r4(mt), "| esperado F1 0.8038")
modo = ytr.groupby(d.loc[ytr.index, "region"]).agg(lambda s: s.mode()[0])
pb = d.loc[yte.index, "region"].map(modo).values
base = {"accuracy": round(float(accuracy_score(yte, pb)), 4), "f1": round(float(f1_score(yte, pb, average="macro")), 4)}
print("baseline region:", base)

# demanda
_, edges = pd.qcut(d.units_expected, 3, retbins=True)
edges[0], edges[-1] = -np.inf, np.inf
d0["demanda"] = pd.cut(d0.units_expected, edges, labels=False).astype(int)
# prediccion todas las filas
Pall = mlp.predict_proba(Xall[Xm.columns]); predall = Pall.argmax(1)
split = np.full(len(d0), 2)
split[d0.index.get_indexer(Xtr.index)] = 0; split[d0.index.get_indexer(Xte.index)] = 1
d0["ridx"] = d0.region.map(ridx)
pred = []
for i, r in enumerate(d0.itertuples()):
    pred.append([int(r.ridx), int(r.product_id), int(r.t) - 1, int(r.units_expected), round(float(r.percentage), 2),
                 round(float(r.meses_inv), 2), int(r.nivel), -1 if np.isnan(r.nivel_obj) else int(r.nivel_obj), int(predall[i]),
                 *[int(round(100 * p)) for p in Pall[i]], int(split[i]), int(r.demanda)])
print("splits:", {k: int((split == k).sum()) for k in (0, 1, 2)})

# desc
d0["sidx"] = d0.subcategory.map(sidx)
gd = d0.groupby(["ridx", "sidx", "t"])
desc = []
for (ri, si, t), gg in gd:
    nl = np.bincount(gg.nivel.values, minlength=4)
    desc.append([int(ri), int(si), int(t) - 1, int(gg.units_sold.sum()), int(gg.units_expected.sum()), int(gg.stock.sum()),
                 int(round(gg.sales_amount.sum())), int(gg.Stock_Restante_Mensual.sum()), round(float(gg.Venta_Promedio_Diaria.sum()), 2), *[int(x) for x in nl]])

# mlp export
sc_ = mlp.named_steps["scaler"]; net = mlp.named_steps["mlp"]
R = lambda a, n: np.round(a, n).tolist()
W1, b1, W2, b2 = [R(net.coefs_[0], 5), R(net.intercepts_[0], 5), R(net.coefs_[1], 5), R(net.intercepts_[1], 5)]
mlp_exp = {"features": list(Xm.columns), "num": NUM, "scaler_mean": R(sc_.mean_, 5), "scaler_scale": R(sc_.scale_, 5),
           "W1": W1, "b1": b1, "W2": W2, "b2": b2}
# verificacion forward
rng = np.random.RandomState(0); ix = rng.choice(len(Xall), 200, replace=False)
Xs = (Xall[Xm.columns].values[ix] - np.array(mlp_exp["scaler_mean"])) / np.array(mlp_exp["scaler_scale"])
h = np.maximum(Xs @ np.array(W1) + np.array(b1), 0); lo = h @ np.array(W2) + np.array(b2)
agree = float(np.mean(lo.argmax(1) == mlp.predict(Xall[Xm.columns].iloc[ix])))
print("acuerdo forward-pass (200 filas) vs sklearn: %.3f" % agree)
assert agree >= 0.995

cm = lambda p: np.round(confusion_matrix(yte, p, normalize="true"), 3).tolist()
metricas = {"mlp": r4(mm), "arbol": r4(mt), "cm_mlp": cm(pm), "cm_arbol": cm(pt),
            "f1_por_clase_mlp": [round(float(v), 4) for v in f1_score(yte, pm, average=None)], "base_region": base}
data = {"meta": {"generado": datetime.date.today().isoformat(), "fuente": "data_DanuStore_Equipo6_Mensual.csv", "sklearn": sklearn.__version__, "filas": int(len(raw))},
        "dims": {"regions": regions, "cats": cats, "subcats": subcats,
                 "months": [f"{2024 + i // 12}-{i % 12 + 1:02d}" for i in range(24)], "niveles": NIVELES,
                 "cortes": [round(float(c), 2) for c in cortes], "products": products},
        "desc": desc, "pr": pr, "clu": clu, "pred": pred, "mlp": mlp_exp, "metricas": metricas}
os.makedirs(os.path.dirname(os.path.abspath(OUT)), exist_ok=True)
with open(OUT, "w", encoding="utf-8") as f:
    f.write("window.DANU = " + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";")
print("archivo:", os.path.abspath(OUT), "| %.2f MB" % (os.path.getsize(OUT) / 1e6))
