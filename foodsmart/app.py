import streamlit as st
import requests
import pandas as pd
import plotly.express as px

st.set_page_config(page_title='FoodSmart', page_icon='🥗', layout='wide')
@st.cache_data(ttl=3600, show_spinner=False)
def consultar(url, params):
    r = requests.get(url, params=params, timeout=12, headers={'User-Agent':'FoodSmartAcademic/1.0 (educational Streamlit project)'})
    r.raise_for_status()
    return r.json()

def obtener(url, params, campo, fuente):
    try:
        datos = consultar(url, params).get(campo) or []
        if not datos: st.info(f'{fuente}: no hay resultados para esta consulta.')
        return datos
    except (requests.RequestException, ValueError) as e:
        st.warning(f'{fuente}: conexión no disponible. Intenta de nuevo más tarde.')
        return []

MEAL='https://www.themealdb.com/api/json/v1/1/'
DRINK='https://www.thecocktaildb.com/api/json/v1/1/'
OFF='https://world.openfoodfacts.org/api/v2/search'
opciones={'Pollo':('chicken_breast','en:chicken'), 'Arroz':('rice','en:rice'), 'Pasta':('pasta','en:pasta'), 'Atún':('tuna','en:tuna'), 'Salmón':('salmon','en:salmon'), 'Papa':('potatoes','en:potatoes')}
st.title('🥗 FoodSmart')
st.markdown('**Tu menú, tus ingredientes, mejores decisiones.**')
st.caption('Planea una comida y compara productos antes de comprar.')
perfil=st.sidebar.radio('Tu perfil',['Laura · Conveniencia','Mariana · Planeación familiar'])
ing=st.sidebar.selectbox('Ingrediente principal',list(opciones))
clave,categoria=opciones[ing]
metrica=st.sidebar.selectbox('Prioridad nutricional',['Proteína','Azúcares','Grasa','Energía'])
st.sidebar.caption('Datos en caché durante 1 hora. Las fuentes pueden no tener cobertura completa.')
if st.sidebar.button('Actualizar datos'):
    consultar.clear()
    st.rerun()
if perfil.startswith('Laura'): st.info('Encuentra un menú rápidamente y compara alternativas.')
else: st.info('Aprovecha ingredientes y prepara una lista de compras. No se muestran precios ni disponibilidad comercial.')
recetas=obtener(MEAL+'filter.php',{'i':clave},'meals','TheMealDB')
productos=obtener(OFF,{'categories_tags_en':categoria.removeprefix('en:'),'page_size':30,'fields':'code,product_name,brands,nutriments'},'products','Open Food Facts')
bebidas=obtener(DRINK+'filter.php',{'a':'Non_Alcoholic'},'drinks','TheCocktailDB')
filas=[]
for p in productos:
    n=p.get('nutriments') or {}
    if not p.get('product_name'): continue
    filas.append({'Producto':p['product_name']+' · '+str(p.get('brands') or p.get('code',''))[:35], 'Proteína':n.get('proteins_100g'), 'Azúcares':n.get('sugars_100g'), 'Grasa':n.get('fat_100g'), 'Energía':n.get('energy-kcal_100g')})
df=pd.DataFrame(filas,columns=['Producto','Proteína','Azúcares','Grasa','Energía']).drop_duplicates('Producto')
for col in ['Proteína','Azúcares','Grasa','Energía']: df[col]=pd.to_numeric(df[col],errors='coerce')
a,b,c=st.columns(3); a.metric('Recetas encontradas',len(recetas)); b.metric('Productos encontrados',len(df)); c.metric('Bebidas sin alcohol',len(bebidas))
st.divider()
izq,der=st.columns([1,1])
lista=[]; nombre='Sin receta'; bebida='Sin bebida'; producto='Sin producto seleccionado'
with izq:
    st.subheader('1 · Elige qué cocinar')
    if recetas:
        mapa={r['idMeal']:r['strMeal'] for r in recetas}
        rid=st.selectbox('Receta',list(mapa),format_func=mapa.get)
        detalle=obtener(MEAL+'lookup.php',{'i':rid},'meals','TheMealDB')
        if detalle:
            r=detalle[0]; nombre=r['strMeal']; st.image(r['strMealThumb'],width=280)
            st.caption('Cocina: '+str(r.get('strArea') or 'Sin especificar'))
            for i in range(1,21):
                ingrediente=(r.get(f'strIngredient{i}') or '').strip()
                if ingrediente: lista.append(f"{(r.get(f'strMeasure{i}') or '').strip()} {ingrediente}".strip())
            with st.expander('Ingredientes y preparación'):
                st.write('\n\n'.join(lista)); st.write(r.get('strInstructions',''))
            st.caption('Recetas originales en inglés.')
with der:
    st.subheader('2 · Compara antes de comprar')
    st.caption('Productos en la categoría del ingrediente elegido; no representan la nutrición de la receta completa.')
    validos=df.dropna(subset=[metrica]).sort_values(metrica,ascending=metrica!='Proteína').head(8)
    if not validos.empty:
        unidad='kcal' if metrica=='Energía' else 'g'
        fig=px.bar(validos,x=metrica,y='Producto',orientation='h',color_discrete_sequence=['#26856a'],labels={metrica:f'{metrica} ({unidad}/100 g)'})
        fig.update_layout(yaxis={'autorange':'reversed'},height=370,margin=dict(l=5,r=5,t=10,b=5))
        st.plotly_chart(fig,use_container_width=True)
        producto=st.selectbox('Producto para tu lista',validos['Producto'].tolist())
        with st.expander('Ver información nutricional'):
            st.dataframe(df.set_index('Producto'),use_container_width=True)
    else: st.info('No hay valores disponibles para esta métrica. Prueba otro ingrediente o indicador.')
st.divider()
st.subheader('3 · Completa tu menú')
if bebidas:
    # Preferencias de acompañamiento heurísticas, no afirmaciones nutricionales.
    terminos=['lemon','lime','tea','orange'] if ing in ['Pollo','Atún','Salmón'] else ['fruit','lemon','punch','tea']
    orden=sorted(bebidas,key=lambda d:sum(t in d['strDrink'].lower() for t in terminos),reverse=True)
    mapa={d['idDrink']:d['strDrink'] for d in orden}
    bid=st.selectbox('Bebida sin alcohol sugerida',list(mapa),format_func=mapa.get)
    d=obtener(DRINK+'lookup.php',{'i':bid},'drinks','TheCocktailDB')
    if d:
        d=d[0]; bebida=d['strDrink']; x,y=st.columns([1,3]); x.image(d['strDrinkThumb'],width=180)
        y.write(d.get('strInstructions') or 'Sin instrucciones')
        for i in range(1,16):
            item=(d.get(f'strIngredient{i}') or '').strip()
            if item: lista.append(f"{(d.get(f'strMeasure{i}') or '').strip()} {item}".strip())
    st.caption('Sugerencia por tipo de ingrediente; no es una recomendación clínica.')
st.subheader('Tu menú y lista de compras')
texto=f'Receta: {nombre}\nProducto: {producto}\nBebida: {bebida}\n\nIngredientes de receta y bebida:\n'+'\n'.join(lista)
st.code(texto,language=None)
st.download_button('Descargar lista de compras',texto,file_name='mi_menu.txt',mime='text/plain')
st.caption('Fuentes: TheMealDB · Open Food Facts (ODbL) · TheCocktailDB. Datos sujetos a disponibilidad; consulta las etiquetas originales.')
