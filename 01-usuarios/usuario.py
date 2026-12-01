from sqlalchemy import Column, Integer, String, DateTime, Enum
from datetime import datetime
# Importamos usando el nombre exacto de tu carpeta
import importlib

# Esto permite importar desde carpetas que empiezan con números
modulo_conexion = importlib.import_module('01-usuarios.conexion')
Base = modulo_conexion.Base

class Usuario(Base):
    __tablename__ = 'usuarios'
    
    id = Column(Integer, primary_key=True)
    nombres = Column(String(100), nullable=False)
    apellidos = Column(String(125), nullable=False)
    tipoDocumento = Column(Enum('CC', 'TI'), nullable=False)
    identificacion = Column(String(250), unique=True, nullable=False)
    email = Column(String(225), unique=True, nullable=False)
    password = Column(String(250), nullable=False)
    estado = Column(Enum('activo', 'inactivo'), default='activo')
    fecha = Column(DateTime, default=datetime.utcnow)