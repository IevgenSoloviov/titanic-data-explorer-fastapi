# Titanic Data Explorer

**Pràctica avaluable — API RESTful amb FastAPI i client d'anàlisi visual**

Projecte en Python per consultar i gestionar els passatgers del Titanic. Inclou una API REST documentada amb OpenAPI/Swagger, un **client independent que fa peticions HTTP reals amb `requests`**, anàlisi amb Pandas, un panell de gràfics amb Matplotlib i una interfície web responsive amb HTML, CSS i JavaScript separats.

## 1. Requisits i dades

- Python **3.10 o superior** (desenvolupat originalment amb Python 3.14).
- Dataset inclòs: `data/titanic3.csv` — **1.309 registres i 14 columnes originals**.
- El servidor afegeix `id`, de manera que el DataFrame del client té **15 columnes**.
- Les operacions de creació i eliminació són **temporals, en memòria**. Reiniciar Uvicorn restaura les dades del CSV original.

## 2. Instal·lació a Windows / PowerShell

Des de la carpeta del projecte:

```powershell
python -m venv .venv
& ".\.venv\Scripts\python.exe" -m pip install -r requirements.txt
```

Si `python` no apunta a la instal·lació correcta i utilitzes Python 3.14 instal·lat a la ruta habitual de Windows, pots crear l'entorn amb:

```powershell
& "$env:LOCALAPPDATA\Programs\Python\Python314\python.exe" -m venv .venv
```

### Terminal 1: executar el servidor

```powershell
& ".\.venv\Scripts\python.exe" -m uvicorn main:app --reload
```

Mantén aquest terminal obert. El servidor escoltarà a `http://127.0.0.1:8000`.

### Terminal 2: executar el client independent

```powershell
& ".\.venv\Scripts\python.exe" .\client.py
```

Aquest procés consulta l'API real, descarrega els 1.309 passatgers amb `skip` / `limit`, neteja valors nuls, calcula les agrupacions, exporta `resultats/panell_titanic.png` i comprova POST/GET/DELETE amb un passatger de prova que després elimina.

## 3. Enllaços locals

| Pàgina / recurs | URL |
| --- | --- |
| Dashboard professional | `http://127.0.0.1:8000/dashboard` |
| Documentació Swagger | `http://127.0.0.1:8000/docs` |
| Documentació ReDoc | `http://127.0.0.1:8000/redoc` |
| Esquema OpenAPI | `http://127.0.0.1:8000/openapi.json` |
| Dades de l'API | `http://127.0.0.1:8000/elements?skip=0&limit=5` |

## 4. Endpoints REST

| Mètode | Ruta | Funció | Respostes principals |
| --- | --- | --- | --- |
| GET | `/` | Missatge, total de registres i documentació | 200 |
| GET | `/elements` | Cerca per nom, filtres `pclass`/`sex`, `skip`, `limit` | 200 / 422 |
| GET | `/elements/{id}` | Consulta un passatger amb ID únic | 200 / 404 / 422 |
| POST | `/elements` | Crea un passatger amb validació Pydantic | 201 / 422 |
| DELETE | `/elements/{id}` | Elimina un passatger, mantenint estables els altres IDs | 200 / 404 / 422 |

El màxim de `limit` és 100. Les dades de cada resposta es documenten amb `BaseModel` de Pydantic i exemples OpenAPI.

### Exemple: cerca per filtres

```http
GET /elements?search=Allison&pclass=1&sex=female&skip=0&limit=10
```

### Exemple: POST

```json
{
  "pclass": 2,
  "survived": 1,
  "name": "Exemple, Mrs. Passatgera de prova",
  "sex": "female",
  "age": 28,
  "sibsp": 0,
  "parch": 0,
  "ticket": "WEB-DEMO-001",
  "fare": 30.5,
  "cabin": null,
  "embarked": "S"
}
```

**Nota:** no cal crear ni eliminar passatgers originals. El client utilitza un registre fictici i l'elimina al final de la seva prova.

## 5. Funcions del dashboard

El dashboard està implementat amb tecnologia web nativa, sense llibreries de JavaScript externes:

1. Targetes amb nombre de passatgers, supervivents i taxa calculats a partir de les dades actuals de l'API.
2. Gràfic PNG amb supervivència per classe/sexe i histograma d'edats, generat amb `client.py`.
3. Cerca per nom, classe i sexe, botó per restablir filtres i pàgines de 12, 24 o 50 registres.
4. Fitxa individual en una finestra modal: GET `/elements/{id}`.
5. Formulari per crear passatgers amb POST `/elements` i errors 422 mostrats a la interfície.
6. Exportació CSV de **tots** els registres que coincideixen amb els filtres aplicats, descarregats per paginació (no només la pàgina actual).
7. Guia integrada de l'API, accés a Swagger i missatges d'estat.

**Important:** el dashboard actualitza les targetes i la taula amb peticions reals. El PNG no es regenera automàticament des del navegador: per reflectir canvis a la imatge cal tornar a executar `client.py`. Els passatgers creats desapareixen en reiniciar el servidor; això és intencionat per a la pràctica, no és persistència en una base de dades. No s'ha afegit autenticació perquè és una aplicació acadèmica local.

## 6. Anàlisi i resultats originals

- **1.309** passatgers.
- **500** supervivents (taxa aproximada de **38,20 %**).
- **263** edats desconegudes i **1** tarifa desconeguda.
- Agrupació amb `groupby(["pclass", "sex"])` per comptar passatgers i supervivents i calcular la taxa per grup.
- Els valors absents no se substitueixen per zero: s'exclouen només dels càlculs que requereixen conèixer-los.

El panell es desa com a `resultats/panell_titanic.png`.

## 7. Proves automatitzades (opcional)

Per verificar l'API sense modificar els passatgers originals:

```powershell
& ".\.venv\Scripts\python.exe" -m pip install -r requirements-dev.txt
& ".\.venv\Scripts\python.exe" -m pytest -q
```

Les proves amb `TestClient` només verifiquen el **servidor**. El client avaluable és `client.py`, que fa peticions amb **`requests` a Uvicorn en execució**.

## 8. Estructura del projecte

```text
Activitat_4_FastAPI_CRUD_Titanic/
├── main.py                       # Servidor i models Pydantic
├── client.py                     # requests, Pandas, Matplotlib i POST/DELETE
├── requirements.txt              # Dependències per a l'execució
├── requirements-dev.txt          # Dependències opcionals de proves
├── README.md
├── .gitignore
├── data/
│   └── titanic3.csv
├── resultats/
│   └── panell_titanic.png
├── tests/
│   └── test_api.py
└── web/
    ├── dashboard.html           # Estructura i contingut
    └── static/
        ├── styles.css           # Estils responsive
        └── dashboard.js         # Peticions i interactivitat
```

## 9. Punts per defensar oralment

- Per què els endpoints tenen mètodes GET/POST/DELETE i quins codis HTTP tornen.
- Com Pydantic comprova els tipus, les classes vàlides i els camps obligatoris.
- Com funciona la paginació (`skip` i `limit`) i per què descarregar totes les pàgines al client.
- Com `pd.to_numeric`, `dropna` i `groupby` permeten analitzar el dataset sense inventar dades.
- Com Matplotlib crea el PNG i com el dashboard el mostra.
- Com `fetch()` consulta l'API des del navegador i `requests` ho fa des de Python.
- Limitacions conscients: sense persistència, sense autenticació i gràfic PNG estàtic.

## 10. Publicació a GitHub

Abans de fer el *push*, verifica que `.gitignore` evita pujar `.venv`, `__pycache__` i fitxers `.env`. **Sí** que cal incloure el CSV del dataset i el PNG de resultats. Publica el repositori i lliura'n l'URL al professor juntament amb una explicació de com s'executa.
