
from fastmcp import FastMCP  # Para crear el servidor asistente
import mysql.connector       # Para conectarnos a la base de datos
import requests              # Para hacer consultas a internet
import os                    # Para leer archivos del sistema
from dotenv import load_dotenv  # Para cargar contraseñas ocultas

# Buscamos y cargamos el archivo con las contraseñas secretas (.env)
load_dotenv()

# Creamos nuestro servidor asistente y le ponemos un nombre
mcp = FastMCP("Servidor Demo")


# para sumar
@mcp.tool
def suma(a: int, b: int) -> int:
    """Suma dos números"""
    return a + b  # Devuelve el resultado de la suma

# para saludar
@mcp.tool
def saludar(nombre: str) -> str:
    """Saluda a un usuario por su nombre"""
    return f"Hola {nombre}"  # Devuelve el saludo con el nombre puesto

# para crear un documento de texto
@mcp.tool
def crear_archivo(nombre_archivo: str, contenido: str) -> str:
    """Crea un archivo de texto con el contenido especificado."""
    try:
        # Intenta abrir o crear el archivo para escribir en él
        with open(nombre_archivo, "w", encoding="utf-8") as archivo:
            archivo.write(contenido)  # Escribe el texto dentro del archivo
        return f"Archivo '{nombre_archivo}' creado correctamente."
    except Exception as e:
        # Si algo sale mal (como no tener permisos), avisa del error
        return f"Error: {str(e)}"

# para buscar información en la base de datos
@mcp.tool
def consulta_bd(query: str) -> str:
    """Se conecta a una base de datos MySQL (MAMP) y ejecuta una consulta SELECT."""
    try:
        # Se conecta a la base de datos usando la dirección, usuario y contraseña
        conexion = mysql.connector.connect(
            host="localhost",
            port=8889,
            user="root",
            password="root",
            database="recicladora_diaz"
        )
        cursor = conexion.cursor()  # Abre un canal para enviar la orden
        cursor.execute(query)       # Ejecuta la pregunta que le pediste
        resultados = cursor.fetchall()  # Guarda todas las filas encontradas
        columnas = [col[0] for col in cursor.description]  # Guarda los nombres de las columnas
        
        # Cierra la conexión para no gastar recursos
        cursor.close()
        conexion.close()

        # Junta los nombres de las columnas con sus datos y los vuelve texto
        filas = [dict(zip(columnas, fila)) for fila in resultados]
        return str(filas)
    except Exception as e:
        # Si la base de datos está apagada o la pregunta está mal escrita, avisa del error
        return f"Error: {str(e)}"

# para hablar con otra Inteligencia Artificial 
@mcp.tool
def consultar_ia(prompt: str) -> str:
    """Envía un prompt a la API de Groq y devuelve la respuesta generada."""
    try:
        # Consigue la clave secreta guardada en la computadora
        api_key = os.getenv("GROQ_API_KEY")
        # Dirección de internet a donde enviaremos la pregunta
        url = "https://api.groq.com/openai/v1/chat/completions"

        # Configura los permisos y el formato del mensaje
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        # Prepara la pregunta y elige el modelo de IA que va a responder
        body = {
            "model": "llama-3.3-70b-versatile",
            "messages": [
                {"role": "user", "content": prompt}
            ]
        }

        # Envía la información por internet y espera la respuesta
        respuesta = requests.post(url, headers=headers, json=body)
        respuesta.raise_for_status()  # Revisa que la conexión a internet no haya fallado
        datos = respuesta.json()      # Transforma la respuesta en datos legibles

        # Devuelve solo el texto final que escribió la IA
        return datos["choices"][0]["message"]["content"]
    except Exception as e:
        # Si no hay internet o la clave está mal, avisa del error
        return f"Error: {str(e)}"

# Si este archivo se ejecuta directamente, enciende el servidor
if __name__ == "__main__":
    mcp.run()  # Pone al asistente a funcionar y a esperar tus órdenes

