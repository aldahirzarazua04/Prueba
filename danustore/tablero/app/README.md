# Tablero DanuStore · app de Streamlit lista para publicar

Esta carpeta contiene todo lo necesario para publicar el tablero con un link fijo en **Streamlit Community Cloud**, que es gratuito:

| Archivo | Para qué sirve |
|---|---|
| `app.py` | El mismo código del notebook `Tablero_DanuStore_Streamlit.ipynb` |
| `data_DanuStore_Equipo6_Mensual.csv` | La base de datos |
| `requirements.txt` | Versiones con las que se probó la app |

Si quieres que aparezca el logo de Danu, sube `logo_danu.png` a esta misma carpeta. La app funciona sin él.

## Publicar (una sola vez)

1. Entra a https://share.streamlit.io e inicia sesión con tu cuenta de GitHub.
2. Da clic en **Create app** y elige **Deploy a public app from GitHub**.
3. Llena el formulario:
   - **Repository:** `aldahirzarazua04/Prueba`
   - **Branch:** `claude/friendly-wozniak-1hc55g`
   - **Main file path:** `danustore/tablero/app/app.py`
4. En *Advanced settings* elige **Python 3.12**.
5. Da clic en **Deploy**. La primera carga tarda unos minutos.
   - Instala las librerías.
   - Entrena la red neuronal.

Al terminar, Streamlit da un link del tipo `https://<nombre>.streamlit.app`, que funciona desde cualquier navegador sin tener Colab abierto.

**Repositorio privado.** Como el repositorio es privado, Streamlit pedirá permiso para leerlo. Si la app queda privada, se puede compartir desde **Settings → Sharing**, ya sea invitando por correo o haciéndola pública.
