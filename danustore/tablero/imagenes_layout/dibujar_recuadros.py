import json, sys
from PIL import Image, ImageDraw, ImageFont
D=sys.argv[1]; R=json.load(open('layout_rects.json')); K=2; ROJO=(200,0,0)
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 30)
caps={k:Image.open(f'lay_{k}.png').convert('RGB') for k in ['plan','dropdown','diag','diag_hover']}
W=40  # tamaño de la etiqueta (px a 2x)
def make(name, cap, spec, numerar=True, extra=None):
    boxes=[b for b in spec['boxes'] if b]+([extra] if extra else [])
    num = numerar and len(boxes)>1
    padc = 36 if num else 16
    c=spec['crop']; x0,y0,x1,y1=c[0]-padc,c[1]-16,c[2]+16,c[3]+16
    im=caps[cap].copy(); dr=ImageDraw.Draw(im)
    for i,b in enumerate(boxes,1):
        r=[(b[0]-4)*K,(b[1]-4)*K,(b[2]+4)*K,(b[3]+4)*K]
        dr.rectangle(r, outline=ROJO, width=6)
        if num:
            t=str(i); lx,ly=r[0]-W-4, r[1]            # etiqueta afuera, a la izquierda de la esquina superior
            if b is extra:                             # el tooltip va al lado derecho
                lx=r[2]+4
            dr.rounded_rectangle([lx,ly,lx+W,ly+W], radius=9, fill=ROJO)
            tb=dr.textbbox((0,0),t,font=F); dr.text((lx+(W-(tb[2]-tb[0]))/2-tb[0], ly+(W-(tb[3]-tb[1]))/2-tb[1]), t, fill='white', font=F)
    out=im.crop((int(x0*K),int(y0*K),int(x1*K),int(y1*K))); out.save(f'{D}/{name}.png')
P,G=R['plan'],R['diag']
make('layout_01_encabezado_filtros_pestanas','plan',R['general'])
make('layout_02_filtro_desplegado','dropdown',R['dropdown'],numerar=False)
make('layout_03_plan_acciones_recomendadas','plan',P['acciones'])
make('layout_04_plan_distribucion_regional','plan',P['distribucion'])
make('layout_05_plan_consulta_producto','plan',P['consulta_producto'])
make('layout_06_plan_consulta_region','plan',P['consulta_region'])
make('layout_07_diag_indicadores_lista','diag',G['kpis_lista'])
make('layout_08_diag_niveles','diag',G['niveles'])
make('layout_09_diag_evolucion_mensual','diag_hover',G['evolucion'],extra=R['tooltip'])
make('layout_10_diag_region','diag',G['region'])
make('layout_11_diag_producto','diag',G['producto'])
make('layout_12_pie_de_pagina','diag',G['pie'],numerar=False)
print('ok')
