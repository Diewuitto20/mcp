from fastmcp import FastMCP
import mysql.connector
import requests
import os
from dotenv import load_dotenv

load_dotenv()

mcp = FastMCP("Servidor Demo")

@mcp.tool
def suma(a: int, b: int) -> int:
    """Suma dos números"""
    return a + b

@mcp.tool
def saludar(nombre: str) -> str:
    """Saluda a un usuario por su nombre"""
    return f"Hola {nombre}"

@mcp.tool
def crear_archivo(nombre_archivo: str, contenido: str) -> str:
    """Crea un archivo de texto con el contenido especificado."""
    try:
        with open(nombre_archivo, "w", encoding="utf-8") as archivo:
            archivo.write(contenido)
        return f"Archivo '{nombre_archivo}' creado correctamente."
    except Exception as e:
        return f"Error: {str(e)}"

@mcp.tool
def consulta_bd(query: str) -> str:
    """Se conecta a una base de datos MySQL (MAMP) y ejecuta una consulta SELECT."""
    try:
        conexion = mysql.connector.connect(
            host="localhost",
            port=8889,
            user="root",
            password="root",
            database="recicladora_diaz"
        )
        cursor = conexion.cursor()
        cursor.execute(query)
        resultados = cursor.fetchall()
        columnas = [col[0] for col in cursor.description]
        cursor.close()
        conexion.close()

        filas = [dict(zip(columnas, fila)) for fila in resultados]
        return str(filas)
    except Exception as e:
        return f"Error: {str(e)}"

@mcp.tool
def consultar_ia(prompt: str) -> str:
    """Envía un prompt a la API de Groq y devuelve la respuesta generada."""
    try:
        api_key = os.getenv("GROQ_API_KEY")
        url = "https://api.groq.com/openai/v1/chat/completions"

        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        body = {
            "model": "llama-3.3-70b-versatile",
            "messages": [
                {"role": "user", "content": prompt}
            ]
        }

        respuesta = requests.post(url, headers=headers, json=body)
        respuesta.raise_for_status()
        datos = respuesta.json()

        return datos["choices"][0]["message"]["content"]
    except Exception as e:
        return f"Error: {str(e)}"

if __name__ == "__main__":
    mcp.run()