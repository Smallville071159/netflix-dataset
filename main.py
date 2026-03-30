"Imginemos que esta app es una bliblioteca de Peliculas"
"la Funcion Load_movies() es el blibliotecario que carga el catalogo de peliculas"
"La funcion get_movies() es el cliente que pide el catalogo de peliculas al blibliotecario"
"La funcion get_movie(id) es el cliente que pide una pelicula especifica al blibliotecario"
"La Funcion chatbot(query) es un asistente que buscalibros"
"la funcion get_movies_by_category(category) es el cliente que pide un catalogo de peliculas por categoria al blibliotecario"

#importamos las librerias/Herramientas para contruir la app
from fastapi import FastAPI, HTTPException #Nos ayuda a crear la API, HTTPException nos ayuda a manejar errores
from fastapi.responses import HTMLResponse, JSONResponse #Nos ayuda a devolver respuestas en formato HTML y JSON
import pandas as pd #Nos ayuda a manejar datos en formato de tablas
import nltk #Nos ayuda a manejar el lenguaje natural
from nltk.tokenize import word_tokenize #Nos ayuda a dividir el texto en palabras individuales
from nltk.corpus import wordnet #Nos ayuda a encontrsar sinónimos de palabras


#Indicamos la ruta donde NLTK buscara los datos descargasos en nuestro computador.
""" Al buscar mi carpate nltk_data, no la encontre en mi ruta, asi que eso fue porque no habia instalado
las librerias, en la terminal primero se instalaron las librerias, pip install nltk y despues; pip install fastapi pandas uvicorn nltk
despues ingrese a python; import nltk
nltk.download('punkt')
nltk.download('wordnet')
nltk.download('stopwords')
"""
nltk.data.path.append(r"C:\Users\willi\AppData\Roaming\nltk_data")



#Descargamos las herramientas necesarrias para el analicis de palabras
nltk.download('punkt') #paquete para dividir frases en palabras
nltk.download('punkt_tab')   # ← importante en NLTK recientes
nltk.download('wordnet') #Paquete para encontrar sinonimos de palabras
nltk.download('stopwords')#


#Funcion para cargar las peliculas desde un archivo CSV
def load_movies():

    #Leemos el archivo que contiene la informacino de peliculas y seleccionamos las columnas relevantes
    fd = pd.read_csv('dataset/netflix_titles.csv')[['show_id', 'title', 'description', 'release_year', 'listed_in', 'rating']] #Cargamos el archivo CSV con la informacion de las peliculas

    #Renombramos las columnas para que sean mas faciles de usar
    fd.columns = ['id', 'title', 'description', 'year', 'category', 'rating'] #Renombramos las columnas para que sean mas faciles de usar

    #Llenamos los espacios vacios con un valor por defecto y convertimos los datos en una lista de diccionarios
    return fd.fillna('').to_dict(orient='records') #Llenamos los espacios vacios con un valor por defecto y convertimos los datos en una lista de diccionarios


#Cargamos las peliculas al iniciar la app
movies_list = load_movies() #Cargamos las peliculas al iniciar la app



def get_synonyms(word):
    # Usamos WordNet para obtener distintas palabras que significan lo mismo.
    return {lemma.name().lower() for syn in wordnet.synsets(word) for lemma in syn.lemmas()}



#Creamos la aplicacion FastAPI, que sea el motor  de nuestra API
app = FastAPI(title="Mi Aplicación de peliculas", version="1.0.0") #Creamos la aplicacion FastAPI, que sea el motor



#Ruta de inicio: Cuando el usuario ingrese a al API vera un mensaje de bienvenida
@app.get("/", tags=["Home"])
def home():
    return HTMLResponse("<h1>Bienvenido a la Biblioteca de Peliculas</h1><p>Usa los endpoints para explorar nuestro catalogo de peliculas.</p>") #Ruta de inicio: Cuando el usuario ingrese a al API vera un mensaje de bienvenida



#Cuando entremos en el navegador Http://localhost:8000/movies, veremos el catalogo de peliculas en formato JSON


#obteniendo lña lsita de peliculas
#Creamos una ruta para obtener todas las peliculas disponibles en el catalogo
@app.get("/movies", tags=["Movies"])
def get_movies():

    #Si hay peliculas las enviamos, si no hay peliculas enviamos un mensaje de error
    if movies_list:
        return movies_list

    raise HTTPException(status_code=500, detail="No se encontraron peliculas en el catalogo")



#Creamos una ruta para obtener una pelicula especifica por su ID
@app.get("/movies/{movie_id}", tags=["Movies"])
def get_movie(movie_id: str):

    #Buscamos la pelicula por su ID en el catalogo
    return next((movie for movie in movies_list if movie['id'] == movie_id), {"Detalle": "Pelicula no encontrada"})



#Ruta para buscar peliculas por categoria especifica
@app.get('/movies/', tags=["Movies"])
def get_movies_by_category(category: str):

    #Buscamos peliculas que coincidan con la categoria solicitada
    results = [m for m in movies_list if category.lower() in m['category'].lower()]

    #Si encontramos peliculas que coincidan con la consulta, las devolvemos
    return {
        "respuesta": "Aquí tienes algunas películas relacionadas." if results else "No encontré películas en esa categoría.",
        "peliculas": results
    }



#Ruta del chatbot que responde con peliculas segun palabras clave en la descripcion
@app.get('/chatbot', tags=["Chatbot"])
def chatbot(query: str):

    #Dividimos la consulta en palabras clave
    query_words = word_tokenize(query.lower())

    #Buscamos sinonimos de las palabras clave para ampliar la busqueda
    synonyms = {word for q in query_words for word in get_synonyms(q)} | set(query_words)

    #Filtramos la lista de peliculas buscando coincidencias en la descripcion de cada pelicula
    results = [m for m in movies_list if any(s in m['category'].lower() for s in synonyms)]

    #Si encontramos peliculas que coincidan con la consulta, las devolvemos, si no encontramos ninguna pelicula, devolvemos un mensaje de error
    return JSONResponse(content={
        "respuesta": "Aquí tienes algunas películas relacionadas." if results else "No encontré películas en esa categoría.",
        "películas": results
    })