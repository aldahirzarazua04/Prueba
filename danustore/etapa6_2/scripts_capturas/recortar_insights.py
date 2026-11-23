# Imágenes de insights sin recuadros: solo la información de cada hallazgo
import json, sys
import numpy as np
from PIL import Image, ImageDraw
D = sys.argv[1]; R = json.load(open('rects_insights.json')); K = 2
CAP = {k: Image.open(f'ins_{k}.png').convert('RGB') for k in ['resumen', 'diag', 'explorar', 'plan']}
BORDE, FONDO = (227, 231, 237), (255, 255, 255)


def pieza(cap, r, recortar=True):
    """Recorta el interior de una tarjeta, quita el espacio en blanco sobrante abajo y le pone un borde fino."""
    im = CAP[cap].crop((int((r[0] + 2) * K), int((r[1] + 2) * K), int((r[2] - 2) * K), int((r[3] - 2) * K)))
    if recortar:
        a = np.asarray(im.convert('L'))[:, 16:-16]
        filas = np.flatnonzero((a < 200).any(axis=1))
        if len(filas):
            im = im.crop((0, 0, im.width, min(im.height, filas[-1] + 36)))
    out = Image.new('RGB', (im.width + 4, im.height + 4), BORDE)
    out.paste(im, (2, 2))
    return out


def fila(imgs, gap=24):
    h = max(i.height for i in imgs); out = Image.new('RGB', (sum(i.width for i in imgs) + gap * (len(imgs) - 1), h), FONDO); x = 0
    for i in imgs: out.paste(i, (x, 0)); x += i.width + gap
    return out


def col(imgs, gap=24):
    w = max(i.width for i in imgs); out = Image.new('RGB', (w, sum(i.height for i in imgs) + gap * (len(imgs) - 1)), FONDO); y = 0
    for i in imgs: out.paste(i, (0, y)); y += i.height + gap
    return out


def guardar(im, nombre, m=24):
    out = Image.new('RGB', (im.width + 2 * m, im.height + 2 * m), FONDO); out.paste(im, (m, m)); out.save(f'{D}/{nombre}')


G, P = R['diag'], R['plan']
k = G['i1']['boxes']
guardar(fila([pieza('diag', k[0]), pieza('diag', k[1]), pieza('diag', k[2])]), '12_insight_compras_vs_ventas.png')
guardar(col([pieza('resumen', R['i7a']['crop']), fila([pieza('resumen', R['i2']['boxes'][1]), pieza('resumen', R['i2']['boxes'][2])])]),
        '13_insight_riesgo_crece.png')
guardar(fila([col([pieza('diag', G['i3']['reg']), pieza('explorar', R['i3b']['crop'])]), pieza('diag', G['i3']['tReg'])]),
        '14_insight_regional.png')
s, t = G['i4']['sub'], G['i4']['tSub']
sub = pieza('diag', [s[0], s[1], s[2], G['i4']['boxes'][0][3] + 12], recortar=False)
tsub = pieza('diag', [t[0], t[1], t[2], G['i4']['boxes'][2][3] + 10], recortar=False)
guardar(fila([col([sub, tsub]), pieza('resumen', R['i4b']['crop'])]), '15_insight_tenis_botas.png')
guardar(pieza('diag', G['i5']['crop']), '16_insight_temporada.png')
guardar(col([pieza('plan', P['i6']['boxes'][0]), pieza('plan', P['i7b']['crop'])]), '17_insight_simulador.png')
guardar(col([pieza('resumen', R['i7a']['crop']), pieza('plan', P['i7b']['crop'])]), '18_insight_north_star.png')
print('ok')
