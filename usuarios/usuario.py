from sqlalchemy import Column, Integer, String, DateTime, Enum
from datetime import datetime
from usuarios.conexion import Base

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
    
    # ¡AQUÍ ESTÁN LAS 3 COLUMNAS QUE FALTABAN!
    idCentro_FK = Column(Integer, nullable=False)
    idRol_FK = Column(Integer, nullable=False)
    idRegional_FK = Column(Integer, nullable=False)