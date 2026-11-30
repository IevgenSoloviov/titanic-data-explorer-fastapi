<p align="center">
  <img src="assets/cover.svg" alt="Titanic Data Explorer: API RESTful, dades del Titanic i comparativa visual de supervivència per classe i sexe" width="100%">
</p>

<p align="center">
  <strong>De 1.309 registres històrics a una experiència interactiva d'exploració de dades.</strong><br>
  Una API real, un client Python independent i una interfície web que parla directament amb el servidor.
</p>

<p align="center">
  <a href="#el-producte"><strong>Veure el producte</strong></a> &nbsp;·&nbsp;
  <a href="#primer-minut"><strong>Posar-lo en marxa</strong></a> &nbsp;·&nbsp;
  <a href="#api-rest"><strong>Explorar l'API</strong></a> &nbsp;·&nbsp;
  <a href="#proves-i-qualitat"><strong>Executar les proves</strong></a>
</p>

---

## El producte

No és només un CSV amb una API al davant. **Titanic Data Explorer** connecta tres peces que funcionen de manera diferenciada, però formen una sola experiència:

| **01 / SERVIDOR** | **02 / ANÀLISI** | **03 / INTERFÍCIE** |
| :--- | :--- | :--- |
| **FastAPI + Pydantic**<br>Rutes REST, cerca, filtres, paginació, validació i errors HTTP. | **requests + Pandas + Matplotlib**<br>Descàrrega completa per HTTP, tractament de dades i dos gràfics exportats. | **HTML + CSS + JavaScript**<br>Indicadors, directori, fitxes de passatgers, creació i exportació CSV. |

### Una interfície per descobrir les dades

<p align="center">
  <img src="assets/dashboard-preview.png" alt="Captura real del dashboard Titanic Data Explorer: capçalera, quatre indicadors i gràfics de supervivència i edats" width="95%">
</p>

<sub>Captura real del dashboard, amb el servidor FastAPI connectat. Els indicadors es calculen amb peticions a l'API.</sub>

<details>
<summary><strong>Veure també el directori interactiu de passatgers</strong></summary>
<br>
<p align="center">
  <img src="assets/passengers-preview.png" alt="Directori de passatgers amb filtres, paginació, accés a fitxes i exportació CSV" width="95%">
</p>

Les consultes admeten **nom, classe i sexe**; la taula mostra **12, 24 o 50 registres per pàgina**. La fitxa individual es carrega amb `GET /elements/{id}` i el formulari de creació envia una petició real a `POST /elements`.
</details>

**Què es pot fer des del navegador?** Consultar els totals i la supervivència, filtrar passatgers, obrir-ne la fitxa completa, crear registres de prova i **exportar totes les coincidències** a CSV, no només la pàgina que es veu a la pantalla.

> [!NOTE]
> **És una aplicació local, no una demo allotjada a Internet.** GitHub mostra el codi, les captures i els gràfics; per utilitzar el dashboard interactiu cal iniciar FastAPI. Les instruccions són a continuació.

---

## Primer minut

Tot el necessari per reproduir el projecte a **Windows / PowerShell**. Es recomana Python **3.10 o superior**; s'ha desenvolupat amb Python **3.14**.

**01 — Descarrega el codi i prepara l'entorn**

```powershell
git clone https://github.com/IevgenSoloviov/titanic-data-explorer-fastapi.git
cd titanic-data-explorer-fastapi
python -m venv .venv
& ".\.venv\Scripts\python.exe" -m pip install -r requirements.txt
```

Si no tens Git, també pots fer servir **Code → Download ZIP** a GitHub i obrir la carpeta descomprimida. No cal activar l'entorn virtual: les comandes utilitzen el seu executable directament.

**02 — Terminal A · Inicia FastAPI**

```powershell
& ".\.venv\Scripts\python.exe" -m uvicorn main:app --reload
```

**03 — Terminal B · Executa l'anàlisi**

Amb la terminal del servidor encara oberta, executa des d'una segona terminal:

```powershell
& ".\.venv\Scripts\python.exe" .\client.py
```

El client descarrega els passatgers, calcula les estadístiques, genera `resultats/panell_titanic.png` i fa una prova de creació i eliminació d'un registre fictici.

**04 — Obre l'experiència**

| Accés local | Per a què serveix |
| :--- | :--- |
| **[127.0.0.1:8000/dashboard](http://127.0.0.1:8000/dashboard)** | Explorar el dashboard interactiu. |
| **[127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)** | Provar els endpoints amb Swagger UI. |
| **[127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)** | Consultar la documentació ReDoc. |
| **[127.0.0.1:8000/openapi.json](http://127.0.0.1:8000/openapi.json)** | Consultar l'especificació OpenAPI. |

<details>
<summary><strong>Alternativa per a Linux / macOS</strong></summary>
<br>

```bash
git clone https://github.com/IevgenSoloviov/titanic-data-explorer-fastapi.git
cd titanic-data-explorer-fastapi
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn main:app --reload
```

En una segona terminal, amb l'entorn activat, executa `python client.py`.
</details>

---

## Arquitectura

El dataset es carrega al **servidor**, no al client. La comunicació entre les parts és mitjançant **HTTP i JSON**.

```mermaid
flowchart LR
    CSV[(titanic3.csv)] --> API["FastAPI · main.py<br/>Pydantic + dades en memòria"]
    API -->|"HTTP / JSON"| CLIENT["client.py<br/>requests + paginació"]
    CLIENT --> DATA["Pandas<br/>neteja + groupby"]
    DATA --> PLOT["Matplotlib<br/>panell_titanic.png"]
    API -->|"fetch() · HTTP / JSON"| WEB["Dashboard<br/>HTML / CSS / JS"]
    PLOT -.-> WEB
```

| Fitxer | Responsabilitat |
| :--- | :--- |
| [`main.py`](main.py) | Càrrega del CSV, identificadors estables, models Pydantic, endpoints i fitxers estàtics. |
| [`client.py`](client.py) | Peticions `requests` reals, paginació automàtica, DataFrame, estadístiques, gràfics i comprovació POST/DELETE. |
| [`web/dashboard.html`](web/dashboard.html) | Estructura semàntica de la interfície, filtres, taula, formulari i diàlegs. |
| [`web/static/dashboard.js`](web/static/dashboard.js) | Peticions `fetch()`, interaccions, estats, paginació i exportació CSV. |
| [`web/static/styles.css`](web/static/styles.css) | Sistema visual responsive i adaptació a dispositius petits. |

---

## API REST

Una API deliberadament petita, amb comportament explícit i errors previsibles.

| Mètode | Ruta | Comportament | HTTP |
| :---: | :--- | :--- | :--- |
| `GET` | `/` | Estat, benvinguda i nombre total de passatgers | `200` |
| `GET` | `/elements` | Llista amb cerca, filtres i paginació | `200` / `422` |
| `GET` | `/elements/{id}` | Recupera un passatger concret | `200` / `404` |
| `POST` | `/elements` | Valida i crea un passatger | `201` / `422` |
| `DELETE` | `/elements/{id}` | Elimina un passatger pel seu identificador | `200` / `404` |

### Filtrar sense descarregar tot el dataset

```http
GET /elements?search=Allison&pclass=1&sex=female&skip=0&limit=10
```

L'API admet **`search`** (nom parcial), **`pclass`** (1, 2 o 3), **`sex`** (`female` / `male`) i la paginació obligatòria **`skip` / `limit`**. El límit màxim és de **100 registres per consulta**.

Una pàgina de resultats té aquesta estructura:

```json
{
  "total_coincidencies": 2,
  "skip": 0,
  "limit": 10,
  "resultats": [
    { "id": 2, "name": "Allison, Miss. Helen Loraine", "pclass": 1, "sex": "female", "survived": 0 },
    { "id": 4, "name": "Allison, Mrs. Hudson J C (Bessie Waldo Daniels)", "pclass": 1, "sex": "female", "survived": 0 }
  ]
}
```

<sub>Exemple abreujat: els registres reals inclouen les 15 columnes retornades per l'API.</sub>

<details>
<summary><strong>Veure un exemple de POST i les regles de Pydantic</strong></summary>
<br>

**Petició:** `POST /elements`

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

El model `PassatgerCrear` exigeix un nom de **2–150 caràcters**, classe `1`/`2`/`3`, supervivència `0`/`1`, sexe `male`/`female` i bitllet no buit. Restringeix l'edat a `0–120`, els comptadors familiars a enters no negatius i la tarifa a valors no negatius. Els camps no reconeguts es rebutgen.

La resposta correcta és **`201 Created`** i conté l'`id` generat pel servidor. Si una dada és invàlida, FastAPI retorna **`422 Unprocessable Entity`**.
</details>

**Identificadors:** els 1.309 registres originals tenen IDs del **0 al 1308**. Un `POST` crea un nou ID, que no canvia els dels altres passatgers. Quan un registre no existeix, `GET` i `DELETE` responen **404**.

---

## Del CSV a les conclusions

El conjunt de dades [`titanic3.csv`](data/titanic3.csv) aporta **1.309 passatgers i 14 columnes originals**. El servidor afegeix un identificador `id`; el client rep **15 columnes**.

El procés analític fa tres coses: converteix les dades JSON en un DataFrame, tracta els valors absents **sense convertir-los en zeros ficticis** i agrupa la supervivència per classe i sexe amb `groupby()`.

### Les xifres que expliquen la història

| Classe | Dones · supervivència | Homes · supervivència |
| :--- | ---: | ---: |
| **1a** | **96,53 %** · 139 de 144 | 34,08 % · 61 de 179 |
| **2a** | **88,68 %** · 94 de 106 | 14,62 % · 25 de 171 |
| **3a** | **49,07 %** · 106 de 216 | 15,21 % · 75 de 493 |

En el dataset hi ha **500 supervivents (38,20 %)**, **263 edats desconegudes** i **1 tarifa desconeguda**. Les edats absents no es representen a l'histograma, i les comparacions són **descriptives, no causals**.

<p align="center">
  <img src="resultats/panell_titanic.png" alt="Visualització generada amb Matplotlib: taxa de supervivència per classe i sexe i histograma d'edats" width="95%">
</p>

<sub>Gràfic de barres agrupades + histograma de les edats conegudes, generats per `client.py` i exportats en format PNG.</sub>

---

## Proves i qualitat

El projecte inclou **8 proves amb `pytest` i `FastAPI TestClient`** per verificar els endpoints sense dependre d'un servidor extern. El client avaluable és independent i utilitza `requests` contra Uvicorn real.

```powershell
& ".\.venv\Scripts\python.exe" -m pip install -r requirements-dev.txt
& ".\.venv\Scripts\python.exe" -m pytest -q
```

```text
8 passed
```

Les proves cobreixen **estat general · paginació · filtres · cerca · consulta individual · errors 404/422 · alta i baixa · recursos web**.

El client completa, a més, aquest recorregut HTTP real:

```text
POST /elements       → 201 Created
GET  /elements/{id}  → 200 OK
DELETE /elements/{id}→ 200 OK
GET  /elements/{id}  → 404 Not Found

Total inicial: 1.309 · Total final: 1.309
```

Les dades de prova es restauren o eliminen en acabar, sense alterar el CSV original.

---

## Fitxers

```text
titanic-data-explorer-fastapi/
├── main.py                      API FastAPI i Pydantic
├── client.py                    requests, Pandas i Matplotlib
├── data/
│   └── titanic3.csv             Dataset original
├── resultats/
│   └── panell_titanic.png       Dos gràfics exportats
├── web/
│   ├── dashboard.html           Interfície
│   └── static/
│       ├── styles.css           Disseny visual
│       └── dashboard.js         Peticions i interaccions
├── tests/
│   └── test_api.py              8 proves automatitzades
├── assets/
│   ├── cover.svg                Portada del README
│   ├── dashboard-preview.png    Captura del dashboard
│   └── passengers-preview.png   Captura del directori
├── requirements.txt             Dependències d'execució
├── requirements-dev.txt         Dependències de proves
├── .gitignore                   Fitxers que no es publiquen
└── README.md                    Documentació del projecte
```

<details>
<summary><strong>Correspondència amb la rúbrica de la pràctica</strong></summary>
<br>

| Criteri | Pes | Evidència |
| :--- | ---: | :--- |
| Arquitectura FastAPI | **20 %** | [`main.py`](main.py), càrrega de dades, models i rutes REST. |
| Pydantic i operacions HTTP | **30 %** | `GET` / `POST` / `DELETE`, validació i codis `201`, `404`, `422`. |
| Client i paginació | **25 %** | [`client.py`](client.py), peticions `requests`, `skip`/`limit` i Pandas. |
| Visualització Matplotlib | **25 %** | [`panell_titanic.png`](resultats/panell_titanic.png), dos gràfics amb eixos, títols i llegenda. |
</details>

---

## Limitacions i futures versions

**Decisions conscients del prototip:**

- **Emmagatzematge en memòria.** Crear o eliminar passatgers no modifica `titanic3.csv`; reiniciar Uvicorn restaura les dades originals.
- **Operacions incloses: GET, POST i DELETE.** `PUT`/`PATCH` no estan implementats; es podrien afegir per editar registres.
- **Gràfic PNG estàtic.** Les targetes i la taula consulten dades actuals; per regenerar la imatge cal executar de nou `client.py`.
- **Sense autenticació ni desplegament públic.** El projecte està preparat per a execució acadèmica local; exposar-lo a Internet requeriria mesures addicionals.

<details>
<summary><strong>Si alguna cosa no arrenca…</strong></summary>
<br>

| Símptoma | Solució habitual |
| :--- | :--- |
| `Connection refused` / `WinError 10061` | Inicia primer Uvicorn a la terminal A. |
| `ModuleNotFoundError` | Instal·la `requirements.txt` amb el Python de `.venv`. |
| No apareix la imatge | Executa `client.py` amb Uvicorn obert. |
| El nombre de registres torna a 1.309 | És el comportament esperat: les altes són temporals. |
</details>

---

<p align="center">
  <strong>TITANIC DATA EXPLORER</strong><br>
  <sub>Una pràctica de Programació d'Intel·ligència Artificial, desenvolupada amb Python i una arquitectura client-servidor.</sub><br><br>
  <a href="https://github.com/IevgenSoloviov/titanic-data-explorer-fastapi">Repositori GitHub</a> ·
  <a href="#primer-minut">Com començar</a> ·
  <a href="tests/test_api.py">Tests</a>
</p>
