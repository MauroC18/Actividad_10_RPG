from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional

# ── Creamos la aplicación FastAPI ──────────────────────────────────────────
app = FastAPI(
    title="RPG API",
    description="API para gestionar personajes y simular batallas de RPG",
    version="1.0.0"
)

# ── Base de datos en memoria (diccionario) ─────────────────────────────────
# Usamos un diccionario simple para guardar personajes sin necesidad de BD
personajes_db = {}
contador_id = 1  # Este número aumenta cada vez que creamos un personaje


# ── Modelo de datos del personaje ─────────────────────────────────────────
# Esto define los campos que debe tener un personaje
class Personaje(BaseModel):
    nombre: str
    color_piel: str
    raza: str
    fuerza: int       # Influye en daño físico
    agilidad: int     # Influye en evasión
    magia: int        # Influye en ataques especiales
    conocimiento: int # Influye en estrategia/bonus


# ══════════════════════════════════════════════════════════════════════════
#  CRUD DE PERSONAJES
# ══════════════════════════════════════════════════════════════════════════

# ── CREAR personaje ── POST /personajes
@app.post("/personajes", summary="Crear un nuevo personaje")
def crear_personaje(personaje: Personaje):
    global contador_id
    nuevo = personaje.dict()
    nuevo["id"] = contador_id
    personajes_db[contador_id] = nuevo
    contador_id += 1
    return {"mensaje": "Personaje creado exitosamente", "personaje": nuevo}


# ── LISTAR todos los personajes ── GET /personajes
@app.get("/personajes", summary="Listar todos los personajes")
def listar_personajes():
    if not personajes_db:
        return {"mensaje": "No hay personajes registrados", "personajes": []}
    return {"personajes": list(personajes_db.values())}


# ── CONSULTAR personaje por ID ── GET /personajes/{id}
@app.get("/personajes/{personaje_id}", summary="Obtener un personaje por ID")
def obtener_personaje(personaje_id: int):
    if personaje_id not in personajes_db:
        raise HTTPException(status_code=404, detail="Personaje no encontrado")
    return personajes_db[personaje_id]


# ── ACTUALIZAR personaje ── PUT /personajes/{id}
@app.put("/personajes/{personaje_id}", summary="Actualizar un personaje")
def actualizar_personaje(personaje_id: int, personaje: Personaje):
    if personaje_id not in personajes_db:
        raise HTTPException(status_code=404, detail="Personaje no encontrado")
    actualizado = personaje.dict()
    actualizado["id"] = personaje_id
    personajes_db[personaje_id] = actualizado
    return {"mensaje": "Personaje actualizado", "personaje": actualizado}


# ── ELIMINAR personaje ── DELETE /personajes/{id}
@app.delete("/personajes/{personaje_id}", summary="Eliminar un personaje")
def eliminar_personaje(personaje_id: int):
    if personaje_id not in personajes_db:
        raise HTTPException(status_code=404, detail="Personaje no encontrado")
    eliminado = personajes_db.pop(personaje_id)
    return {"mensaje": f"Personaje '{eliminado['nombre']}' eliminado correctamente"}


# ══════════════════════════════════════════════════════════════════════════
#  SISTEMA DE BATALLAS
# ══════════════════════════════════════════════════════════════════════════

# ── SIMULAR BATALLA ── GET /batalla?id1=1&id2=2
@app.get("/batalla", summary="Simular batalla entre dos personajes")
def batalla(id1: int, id2: int):
    # Verificar que ambos personajes existen
    if id1 not in personajes_db:
        raise HTTPException(status_code=404, detail=f"Personaje con ID {id1} no encontrado")
    if id2 not in personajes_db:
        raise HTTPException(status_code=404, detail=f"Personaje con ID {id2} no encontrado")

    p1 = personajes_db[id1]
    p2 = personajes_db[id2]

    # ── Lógica de combate ──────────────────────────────────────────────
    # Cada atributo aporta un porcentaje al puntaje total:
    #   Fuerza        → daño físico        (peso: 35%)
    #   Agilidad      → evasión            (peso: 25%)
    #   Magia         → ataques especiales (peso: 25%)
    #   Conocimiento  → bonus estratégico  (peso: 15%)

    def calcular_puntaje(p):
        return (
            p["fuerza"]       * 0.35 +
            p["agilidad"]     * 0.25 +
            p["magia"]        * 0.25 +
            p["conocimiento"] * 0.15
        )

    puntaje1 = round(calcular_puntaje(p1), 2)
    puntaje2 = round(calcular_puntaje(p2), 2)

    # Determinar ganador
    if puntaje1 > puntaje2:
        ganador = p1["nombre"]
        perdedor = p2["nombre"]
    elif puntaje2 > puntaje1:
        ganador = p2["nombre"]
        perdedor = p1["nombre"]
    else:
        ganador = "Empate"
        perdedor = "Empate"

    # Retornar resultado detallado
    return {
        "resultado": {
            "ganador": ganador,
            "perdedor": perdedor if ganador != "Empate" else "Ninguno",
            "es_empate": ganador == "Empate"
        },
        "puntajes": {
            p1["nombre"]: puntaje1,
            p2["nombre"]: puntaje2
        },
        "detalle_combate": {
            p1["nombre"]: {
                "daño_fisico":       round(p1["fuerza"]       * 0.35, 2),
                "evasion":           round(p1["agilidad"]     * 0.25, 2),
                "ataque_especial":   round(p1["magia"]        * 0.25, 2),
                "bonus_estrategico": round(p1["conocimiento"] * 0.15, 2),
            },
            p2["nombre"]: {
                "daño_fisico":       round(p2["fuerza"]       * 0.35, 2),
                "evasion":           round(p2["agilidad"]     * 0.25, 2),
                "ataque_especial":   round(p2["magia"]        * 0.25, 2),
                "bonus_estrategico": round(p2["conocimiento"] * 0.15, 2),
            }
        }
    }