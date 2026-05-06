from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List
import datetime
from sqlalchemy import create_engine, Column, Integer, Float, String, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import sessionmaker, relationship

# 1. BASE DE DATOS REAL
DATABASE_URL = "postgresql://postgres:postgres123.@localhost:5432/ia_natacion"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# --- ENTIDADES REALES ---
class Nadador(Base):
    __tablename__ = "nadadores"
    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String)
    nivel = Column(String)

class Sesion(Base):
    __tablename__ = "sesiones"
    id = Column(Integer, primary_key=True)
    nadador_id = Column(Integer, ForeignKey("nadadores.id"))
    fecha = Column(DateTime, default=datetime.datetime.utcnow)
    metricas = relationship("Metrica", backref="sesion")

class Metrica(Base):
    __tablename__ = "metricas"
    id = Column(Integer, primary_key=True)
    sesion_id = Column(Integer, ForeignKey("sesiones.id"))
    swolf = Column(Float)
    eficiencia = Column(Float)
    angulo = Column(Float)
    horizontal = Column(Boolean)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)

# Crear tablas automáticamente
Base.metadata.create_all(bind=engine)

# 2. BACKEND API
app = FastAPI(title="IA Natación PRO - API Oficial")

class MetricaIn(BaseModel):
    swolf: float
    eficiencia: float
    angulo: float
    horizontal: bool

class SesionIn(BaseModel):
    nadador_id: int
    estilo: str
    metricas: List[MetricaIn]

# --- LOS 4 ENDPOINTS CRÍTICOS ---

@app.post("/sesiones/guardar") # POST 1: Guardar Datos Biomecánicos
async def guardar_sesion(data: SesionIn):
    db = SessionLocal()
    try:
        nueva_sesion = Sesion(nadador_id=data.nadador_id)
        db.add(nueva_sesion)
        db.commit()
        db.refresh(nueva_sesion)
        for m in data.metricas:
            db.add(Metrica(
                sesion_id=nueva_sesion.id,
                swolf=m.swolf,
                eficiencia=m.eficiencia,
                angulo=m.angulo,
                horizontal=m.horizontal
            ))
        db.commit()
        return {"status": "success", "sesion_id": nueva_sesion.id}
    finally:
        db.close()

@app.post("/rag/consultar") # POST 2: Consultoría IA (RAG)
async def consultar_rag(pregunta: str):
    # Simulación de respuesta basada en manuales FINA
    respuesta = f"Análisis FINA: Para mejorar tu SWOLF, enfócate en la fase de empuje..."
    return {"respuesta": respuesta}

@app.get("/nadador/{id}/progreso") # GET 1: Gráficos de Progresión
async def obtener_progreso(id: int):
    db = SessionLocal()
    try:
        res = db.query(Metrica).join(Sesion).filter(Sesion.nadador_id == id).order_by(Metrica.id.desc()).limit(20).all()
        return {"progreso": [{"fecha": m.timestamp.strftime("%H:%M"), "swolf": m.swolf} for m in reversed(res)]}
    finally:
        db.close()

@app.get("/competencias/marcas") # GET 2: Comparativa de Marcas Mínimas
async def obtener_marcas():
    return {
        "Elite": {"swolf": 30, "eficiencia": 90},
        "Avanzado": {"swolf": 45, "eficiencia": 75},
        "Intermedio": {"swolf": 60, "eficiencia": 50}
    }

# Inicializar usuario de prueba
db = SessionLocal()
if not db.query(Nadador).first():
    db.add(Nadador(id=1, nombre="Nadador Pro", nivel="Intermedio"))
    db.commit()
db.close()