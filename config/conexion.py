import mysql.connector
from mysql.connector import Error

def conectar():
    try:
        database = mysql.connector.connect(
            host='127.0.0.1',
            user='root',
            password='',
            database='proyecto_arc'
        )
        if database.is_connected():
            cursor = database.cursor()
            return [database, cursor]
    except Error as e:
        print(f"\n[Error de conexión a MySQL]: {e}")
        return [None, None]