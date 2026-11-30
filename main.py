"""API RESTful del Titanic: consulta, alta i baixa de passatgers en memòria."""

import json
from pathlib import Path
from typing import Literal

import pandas as pd
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field


# -----------------------------------------------------------------------------
# 1. Configuració i càrrega del dataset
# -----------------------------------------------------------------------------
CARPETA_PROJECTE = Path(__file__).resolve().parent
RUTA_DATASET = CARPETA_PROJECTE / "data" / "titanic3.csv"
CARPETA_WEB = CARPETA_PROJECTE / "web"
CARPETA_RESULTATS = CARPETA_PROJECTE / "resultats"

if not RUTA_DATASET.is_file():
    raise FileNotFoundError(f"No s'ha trobat el dataset: {RUTA_DATASET}")

df_titanic = pd.read_csv(RUTA_DATASET)

if len(df_titanic) < 100 or len(df_titanic.columns) < 5:
    raise ValueError("El dataset no compleix els requisits mínims.")

# Convertim les dades a registres JSON compatibles amb l'API.
# Els valors desconeguts (NaN) es transformen en null.
registres = json.loads(df_titanic.to_json(orient="records"))

# Utilitzem identificadors únics que no canvien quan s'elimina un registre.
elements = {
    index: {"id": index, **registre}
    for index, registre in enumerate(registres)
}
seguent_id = len(elements)


# -----------------------------------------------------------------------------
# 2. Inicialització de FastAPI i recursos web
# -----------------------------------------------------------------------------
app = FastAPI(
    title="API RESTful del Titanic",
    description=(
        "Servei RESTful per consultar i gestionar els passatgers del Titanic "
        "a partir del fitxer `titanic3.csv`.\n\n"
        "**Flux principal:** `GET /elements` (filtres i paginació), "
        "`GET /elements/{id}` (consulta individual), "
        "`POST /elements` (creació validada), "
        "`DELETE /elements/{id}` (eliminació).\n\n"
        "**Codis HTTP:** `200` consulta/eliminació, `201` creació, "
        "`404` registre inexistent i `422` dades invàlides.\n\n"
        "**Persistència:** dades en memòria; el CSV original no es modifica i "
        "els canvis es perden quan es reinicia el servidor.\n\n"
        "**Interfície visual:** [/dashboard](/dashboard) · "
        "**Client Python:** `client.py` (requests, Pandas i Matplotlib)."
    ),
    version="1.1.0",
    openapi_tags=[
        {
            "name": "General",
            "description": "Informació general del servidor i nombre de registres.",
        },
        {
            "name": "Elements",
            "description": "Consulta paginada, cerca, filtres, creació i eliminació de passatgers.",
        },
    ],
)


# Els recursos estàtics permeten servir el PNG, el CSS i el JavaScript.
app.mount(
    "/resultats",
    StaticFiles(directory=CARPETA_RESULTATS),
    name="resultats",
)

app.mount(
    "/static",
    StaticFiles(directory=CARPETA_WEB / "static"),
    name="static",
)


@app.get("/dashboard", include_in_schema=False)
def mostrar_dashboard():
    """Mostra la interfície visual del projecte."""
    return FileResponse(CARPETA_WEB / "dashboard.html")


# -----------------------------------------------------------------------------
# 3. Esquemes de dades i validació amb Pydantic
# -----------------------------------------------------------------------------
class PassatgerCrear(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
        json_schema_extra={
            "examples": [{
                "pclass": 2,
                "survived": 1,
                "name": "Exemple, Mrs. Passatgera de prova",
                "sex": "female",
                "age": 28,
                "sibsp": 0,
                "parch": 0,
                "ticket": "WEB-DEMO-001",
                "fare": 30.5,
                "cabin": None,
                "embarked": "S",
            }],
        },
    )

    pclass: Literal[1, 2, 3]
    survived: Literal[0, 1]
    name: str = Field(min_length=2, max_length=150)
    sex: Literal["male", "female"]
    age: float | None = Field(default=None, ge=0, le=120)
    sibsp: int = Field(default=0, ge=0)
    parch: int = Field(default=0, ge=0)
    ticket: str = Field(min_length=1)
    fare: float | None = Field(default=None, ge=0)
    cabin: str | None = None
    embarked: Literal["C", "Q", "S"] | None = None


class PassatgerResposta(BaseModel):
    """Defineix l'estructura d'un passatger retornat per l'API."""

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "id": 0,
                    "pclass": 1,
                    "survived": 1,
                    "name": "Allen, Miss. Elisabeth Walton",
                    "sex": "female",
                    "age": 29,
                    "sibsp": 0,
                    "parch": 0,
                    "ticket": "24160",
                    "fare": 211.3375,
                    "cabin": "B5",
                    "embarked": "S",
                    "boat": "2",
                    "body": None,
                    "home.dest": "St Louis, MO",
                }
            ]
        }
    )

    id: int
    pclass: int
    survived: int
    name: str
    sex: str
    age: float | None = None
    sibsp: int
    parch: int
    ticket: str
    fare: float | None = None
    cabin: str | None = None
    embarked: str | None = None
    boat: str | None = None
    body: float | None = None
    home_dest: str | None = Field(default=None, alias="home.dest")


class PaginaPassatgers(BaseModel):
    """Defineix la resposta d'una consulta paginada de passatgers."""

    total_coincidencies: int
    skip: int
    limit: int
    resultats: list[PassatgerResposta]


class PassatgerCreatResposta(BaseModel):
    """Defineix la resposta després de crear un passatger."""

    missatge: str
    id: int
    element: PassatgerResposta


class PassatgerEliminatResposta(BaseModel):
    """Defineix la resposta després d'eliminar un passatger."""

    missatge: str
    id_eliminat: int
    total_registres: int


class InformacioGeneralResposta(BaseModel):
    """Defineix la resposta informativa de la ruta principal."""

    missatge: str
    total_registres: int
    documentacio: str


# -----------------------------------------------------------------------------
# 4. Endpoints REST de l'API
# -----------------------------------------------------------------------------
@app.get(
    "/",
    response_model=InformacioGeneralResposta,
    tags=["General"],
    summary="Estat general del servei",
)
def informacio_general():
    """Retorna la informació principal del servei web."""
    return {
        "missatge": "Benvingut/da a l'API RESTful del Titanic!",
        "total_registres": len(elements),
        "documentacio": "/docs",
    }


@app.get(
    "/elements",
    response_model=PaginaPassatgers,
    tags=["Elements"],
    summary="Consultar passatgers amb filtres i paginació",
    response_description="Total de coincidències i llista de passatgers de la pàgina.",
)
def llistar_elements(
    search: str | None = Query(
        default=None, min_length=1,
        description="Cerca pel nom, sense distingir majúscules."
    ),
    pclass: int | None = Query(
        default=None, ge=1, le=3, description="Classe: 1, 2 o 3."
    ),
    sex: str | None = Query(
        default=None, pattern="^(male|female)$",
        description="Sexe: male o female."
    ),
    skip: int = Query(
        default=0, ge=0, description="Nombre de registres a saltar."
    ),
    limit: int = Query(
        default=100, ge=1, le=100,
        description="Màxim de registres retornats (1–100)."
    ),
):
    """Consulta els passatgers amb filtres opcionals i paginació."""

    resultats = list(elements.values())

    # La cerca és parcial i no diferencia majúscules de minúscules.
    if search is not None:
        cerca = search.strip().casefold()
        resultats = [
            element for element in resultats
            if cerca in str(element.get("name") or "").casefold()
        ]

    # Els filtres poden combinar-se en una mateixa petició.
    if pclass is not None:
        resultats = [
            element for element in resultats
            if element["pclass"] == pclass
        ]

    if sex is not None:
        resultats = [
            element for element in resultats
            if element["sex"] == sex
        ]

    total_coincidencies = len(resultats)

    # Calculem el total abans de paginar perquè el client conegui les coincidències.
    resultats = resultats[skip:skip + limit]

    return {
        "total_coincidencies": total_coincidencies,
        "skip": skip,
        "limit": limit,
        "resultats": resultats,
    }


@app.get(
    "/elements/{id}",
    response_model=PassatgerResposta,
    tags=["Elements"],
    summary="Consultar la fitxa d'un passatger",
    responses={404: {"description": "Passatger no trobat"}},
)
def obtenir_element(id: int):
    """Retorna un passatger pel seu ID o un error 404 si no existeix."""

    element = elements.get(id)

    if element is None:
        raise HTTPException(
            status_code=404,
            detail=f"No s'ha trobat cap passatger amb ID {id}.",
        )

    return element


@app.post(
    "/elements",
    response_model=PassatgerCreatResposta,
    status_code=201,
    tags=["Elements"],
    summary="Crear un passatger amb Pydantic",
    response_description="Identificador únic i registre creat.",
)
def crear_element(passatger: PassatgerCrear):
    """Crea un passatger validat i li assigna un ID únic."""
    global seguent_id

    nou_element = {
        "id": seguent_id,
        **passatger.model_dump(),
        "boat": None,
        "body": None,
        "home.dest": None,
    }

    elements[seguent_id] = nou_element
    seguent_id += 1

    return {
        "missatge": "Passatger creat correctament.",
        "id": nou_element["id"],
        "element": nou_element,
    }


@app.delete(
    "/elements/{id}",
    response_model=PassatgerEliminatResposta,
    status_code=200,
    tags=["Elements"],
    summary="Eliminar un passatger per identificador",
    responses={404: {"description": "Passatger no trobat"}},
)
def eliminar_element(id: int):
    """Elimina un passatger sense alterar els IDs dels altres registres."""

    if id not in elements:
        raise HTTPException(
            status_code=404,
            detail=f"No s'ha trobat cap passatger amb ID {id}.",
        )

    del elements[id]

    return {
        "missatge": "Passatger eliminat correctament.",
        "id_eliminat": id,
        "total_registres": len(elements),
    }
