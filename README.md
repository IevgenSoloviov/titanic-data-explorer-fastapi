<div align="center">

# 🚢 Titanic Data Explorer

### API RESTful · Anàlisi de dades · Dashboard interactiu

**Projecte acadèmic de Python que connecta una API FastAPI, un client HTTP independent i una interfície web per explorar les dades dels passatgers del Titanic.**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-REST_API-009688?logo=fastapi&logoColor=white)
![Pydantic](https://img.shields.io/badge/Pydantic-validaci%C3%B3-E92063)
![Pandas](https://img.shields.io/badge/Pandas-an%C3%A0lisi-150458?logo=pandas&logoColor=white)
![Matplotlib](https://img.shields.io/badge/Matplotlib-visualitzaci%C3%B3-3366AA)
![HTML CSS JS](https://img.shields.io/badge/Web-HTML_%7C_CSS_%7C_JS-23395D)

**[Dashboard local](http://127.0.0.1:8000/dashboard)** · **[Swagger UI](http://127.0.0.1:8000/docs)** · **[Codi del client](client.py)** · **[Proves](tests/test_api.py)**

</div>

> [!IMPORTANT]
> **El dashboard és una aplicació local, no una web desplegada a Internet.** Per obrir els enllaços `127.0.0.1` primer cal descarregar el repositori i iniciar el servidor FastAPI seguint l'apartat d'[instal·lació i execució](#3-installació-i-execució).

---

## Índex

1. [Presentació i objectius](#1-presentació-i-objectius)
2. [Funcionalitats implementades](#2-funcionalitats-implementades)
3. [Instal·lació i execució](#3-installació-i-execució)
4. [Arquitectura i flux de dades](#4-arquitectura-i-flux-de-dades)
5. [Documentació de l'API REST](#5-documentació-de-lapi-rest)
6. [Client independent i tractament de dades](#6-client-independent-i-tractament-de-dades)
7. [Resultats de l'anàlisi i gràfics](#7-resultats-de-lanàlisi-i-gràfics)
8. [Interfície web interactiva](#8-interfície-web-interactiva)
9. [Proves i verificació](#9-proves-i-verificació)
10. [Estructura del repositori](#10-estructura-del-repositori)
11. [Relació amb els criteris d'avaluació](#11-relació-amb-els-criteris-davaluació)
12. [Limitacions i possibles ampliacions](#12-limitacions-i-possibles-ampliacions)
13. [Guia per a la defensa oral](#13-guia-per-a-la-defensa-oral)

---

## 1. Presentació i objectius

**Titanic Data Explorer** és la resolució de la pràctica avaluable **«API RESTful amb FastAPI i client d'anàlisi visual»**. El projecte parteix del fitxer `titanic3.csv` i integra tres parts diferenciades que es comuniquen mitjançant HTTP:

- **Servidor REST:** publica els passatgers, permet consultar-los amb filtres i paginació, valida les altes i gestiona les eliminacions.
- **Client Python independent:** consulta l'API amb `requests`, recupera totes les pàgines, analitza les dades amb Pandas i crea gràfics amb Matplotlib.
- **Interfície web:** ofereix una manera visual d'explorar passatgers, veure fitxes, crear registres de prova i exportar resultats filtrats.

### Dataset utilitzat

| Característica | Valor |
| --- | ---: |
| Fitxer d'origen | [`data/titanic3.csv`](data/titanic3.csv) |
| Registres originals | **1.309** |
| Columnes del CSV | **14** |
| Columnes retornades per l'API | **15**, incloent-hi `id` |
| Supervivents | **500** |
| Taxa global de supervivència | **38,20 %** |

El dataset inclou variables de tipus numèric i textual, com ara la classe, el sexe, l'edat, la supervivència, la tarifa, el bitllet i el port d'embarcament.

## 2. Funcionalitats implementades

| Component | Funcionalitats |
| --- | --- |
| **FastAPI** | Endpoints `GET`, `POST` i `DELETE`; filtre per nom, classe i sexe; paginació `skip`/`limit`; identificadors estables. |
| **Pydantic** | Models d'entrada i sortida, comprovació de tipus, camps obligatoris, restriccions i respostes HTTP `422`. |
| **Client amb `requests`** | Peticions HTTP reals, descàrrega completa per pàgines i prova integrada de creació, consulta i eliminació. |
| **Pandas** | Conversió de JSON a DataFrame, tractament de valors nuls, agrupacions i percentatges de supervivència. |
| **Matplotlib** | Panell de dos gràfics amb eixos, títols i llegendes, exportat a PNG. |
| **Dashboard web** | KPIs, fitxa individual, formulari POST, cerca i filtres, paginació, exportació CSV, notificacions i disseny adaptable. |
| **Qualitat i documentació** | Swagger/OpenAPI, ReDoc, README, `.gitignore` i vuit proves automatitzades amb `pytest`. |

> El projecte implementa les operacions **GET, POST i DELETE** especificades a l'enunciat detallat. L'operació d'actualització (`PUT`/`PATCH`) no està implementada; seria una ampliació futura per completar les quatre operacions CRUD clàssiques.

## 3. Instal·lació i execució

### 3.1. Requisits previs

- **Python 3.10 o superior**; el projecte s'ha desenvolupat i comprovat amb Python **3.14**.
- **Git**, per clonar el repositori; alternativament, es pot descarregar com a ZIP.
- Un navegador modern per utilitzar `/dashboard`.
- Connexió local amb el servidor en el port **8000**.

### 3.2. Descarregar el projecte

```powershell
git clone https://github.com/IevgenSoloviov/titanic-data-explorer-fastapi.git
cd titanic-data-explorer-fastapi
```

Si descarregues el ZIP des de GitHub, descomprimeix-lo i obre un terminal dins de la carpeta on es troba `main.py`.

### 3.3. Preparar l'entorn virtual — Windows / PowerShell

```powershell
python -m venv .venv
& ".\.venv\Scripts\python.exe" -m pip install -r requirements.txt
```

Si el comandament `python` no apunta a la instal·lació adequada, i tens Python 3.14 a la ubicació habitual de Windows, pots utilitzar:

```powershell
& "$env:LOCALAPPDATA\Programs\Python\Python314\python.exe" -m venv .venv
& ".\.venv\Scripts\python.exe" -m pip install -r requirements.txt
```

No cal activar `.venv`: les comandes utilitzen directament el Python de l'entorn virtual.

<details>
<summary><strong>Alternativa per a Linux i macOS</strong></summary>

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn main:app --reload
```

Per executar després el client, obre una **segona terminal** a la mateixa carpeta, activa-hi l'entorn i utilitza `python client.py`.

</details>

### 3.4. Terminal 1 — Iniciar el servidor

```powershell
& ".\.venv\Scripts\python.exe" -m uvicorn main:app --reload
```

El servidor estarà preparat quan aparegui:

```text
Uvicorn running on http://127.0.0.1:8000
Application startup complete.
```

**Mantén aquesta terminal oberta** mentre utilitzis el dashboard o el client Python.

### 3.5. Obrir les pàgines

| Recurs | URL local | Utilitat |
| --- | --- | --- |
| **Dashboard** | <http://127.0.0.1:8000/dashboard> | Interfície de consulta i gestió. |
| **Swagger UI** | <http://127.0.0.1:8000/docs> | Documentació interactiva i proves HTTP. |
| **ReDoc** | <http://127.0.0.1:8000/redoc> | Referència alternativa de l'API. |
| **OpenAPI** | <http://127.0.0.1:8000/openapi.json> | Especificació JSON de l'API. |
| **Consulta d'exemple** | <http://127.0.0.1:8000/elements?skip=0&limit=5> | Primera pàgina de cinc passatgers. |

### 3.6. Terminal 2 — Executar el client d'anàlisi

Amb Uvicorn encara en funcionament, obre **una segona terminal** dins del projecte i executa:

```powershell
& ".\.venv\Scripts\python.exe" .\client.py
```

El client descarregarà els passatgers mitjançant HTTP, mostrarà l'anàlisi al terminal, generarà `resultats/panell_titanic.png` i verificarà POST/GET/DELETE amb un registre fictici que elimina al final.

## 4. Arquitectura i flux de dades

```mermaid
flowchart TD
    CSV["data/titanic3.csv<br/>1.309 passatgers"] --> S["FastAPI · main.py<br/>Pydantic · dades en memòria"]
    S -->|"HTTP / JSON"| C["Client independent · client.py<br/>requests + paginació"]
    C --> P["Pandas<br/>neteja + groupby"]
    P --> M["Matplotlib<br/>panell_titanic.png"]
    S -->|"fetch · HTTP / JSON"| W["Dashboard web<br/>HTML + CSS + JavaScript"]
    M -->|"/resultats/panell_titanic.png"| W
    W --> E["Consulta · filtres · POST<br/>fitxes · exportació CSV"]
```

### Responsabilitats de cada tecnologia

- **FastAPI (`main.py`):** exposa les rutes, tracta les peticions i genera respostes HTTP.
- **Pydantic:** valida les entrades i defineix els esquemes JSON de resposta, visibles a Swagger.
- **`requests` (`client.py`):** accedeix al servidor per HTTP; **no importa `main.py` ni utilitza `TestClient`**.
- **Pandas:** transforma les respostes JSON en un DataFrame, prepara variables i calcula agregacions.
- **Matplotlib:** desa els gràfics analítics com a fitxer d'imatge.
- **HTML, CSS i JavaScript:** presenten les dades i consulten els mateixos endpoints des del navegador amb `fetch()`.

Aquesta separació permet provar el servidor, el client i la interfície web de manera independent.

## 5. Documentació de l'API REST

### 5.1. Endpoints

| Mètode | Endpoint | Descripció | Codis principals |
| :---: | --- | --- | --- |
| `GET` | `/` | Informació general i total de registres. | `200` |
| `GET` | `/elements` | Llista amb filtres i paginació. | `200`, `422` |
| `GET` | `/elements/{id}` | Fitxa completa d'un passatger. | `200`, `404`, `422` |
| `POST` | `/elements` | Crea un passatger validat amb Pydantic. | `201`, `422` |
| `DELETE` | `/elements/{id}` | Elimina un registre identificat pel seu ID. | `200`, `404`, `422` |

**Significat dels codis:** `200` operació correcta · `201` recurs creat · `404` recurs inexistent · `422` petició amb dades o paràmetres invàlids.

### 5.2. Filtres i paginació

`GET /elements` accepta els paràmetres següents:

| Paràmetre | Tipus | Comportament |
| --- | --- | --- |
| `search` | Text opcional | Cerca parcial pel nom, sense distingir majúscules i minúscules. |
| `pclass` | Enter opcional | Classe **1**, **2** o **3**. |
| `sex` | Text opcional | `male` o `female`. |
| `skip` | Enter, per defecte `0` | Nombre de registres que se salten. Ha de ser ≥ 0. |
| `limit` | Enter, per defecte `100` | Registres per pàgina, entre **1 i 100**. |

Exemple de cerca combinada:

```http
GET /elements?search=Allison&pclass=1&sex=female&skip=0&limit=10
```

Exemple del format de resposta (fragment abreujat):

```json
{
  "total_coincidencies": 2,
  "skip": 0,
  "limit": 10,
  "resultats": [
    {
      "id": 2,
      "name": "Allison, Miss. Helen Loraine",
      "pclass": 1,
      "sex": "female",
      "survived": 0
    },
    {
      "id": 4,
      "name": "Allison, Mrs. Hudson J C (Bessie Waldo Daniels)",
      "pclass": 1,
      "sex": "female",
      "survived": 0
    }
  ]
}
```

> El JSON real retorna **tots els camps** dels passatgers, incloent-hi `id`, `ticket`, `fare`, `embarked`, `boat` i `home.dest`. Aquí es mostren només els més rellevants per facilitar la lectura.

### 5.3. Exemple de creació d'un passatger

Petició `POST /elements`, amb cos JSON:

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

Resposta esperada: **HTTP `201 Created`**, amb `missatge`, `id` assignat i `element` complet. L'identificador **no s'ha d'enviar**: el genera el servidor.

El model `PassatgerCrear` comprova, entre altres regles:

- `pclass`: únicament 1, 2 o 3; `survived`: únicament 0 o 1.
- `sex`: `male` o `female`; `embarked`: `C`, `Q`, `S` o `null`.
- `name`: text obligatori d'entre 2 i 150 caràcters; `ticket`: text obligatori no buit.
- `age`: opcional, de 0 a 120; `fare`: opcional, valor no negatiu.
- `sibsp` i `parch`: enters no negatius.
- Camps addicionals no definits: **rebutjats** per Pydantic (`extra="forbid"`).

Una petició incorrecta retorna **HTTP `422`** i informa dels camps que no compleixen la validació.

### 5.4. Consultar i eliminar un registre

1. Crea un **passatger fictici** mitjançant `POST /elements` i anota l'ID retornat.
2. Consulta'l amb `GET /elements/{id}`: resposta `200`.
3. Elimina **aquest mateix ID fictici** amb `DELETE /elements/{id}`: resposta `200`.
4. Repeteix la consulta: resposta `404`, perquè el passatger ja no existeix.

**Precaució:** DELETE modifica les dades en memòria. No utilitzis l'ID d'un passatger original per fer les proves.

## 6. Client independent i tractament de dades

El fitxer [`client.py`](client.py) compleix el recorregut d'anàlisi complet **sense accedir directament al CSV ni importar les variables del servidor**.

1. Fa peticions `requests.get()` reals a `http://127.0.0.1:8000/elements`.
2. Recorre automàticament totes les pàgines amb `skip` i `limit=100` fins a completar la descàrrega.
3. Converteix la llista de registres JSON en un `pd.DataFrame`.
4. Comprova que el DataFrame no estigui buit i que no hi hagi IDs duplicats.
5. Converteix les columnes numèriques amb `pd.to_numeric(errors="coerce")` i normalitza el sexe.
6. Calcula recomptes, supervivents i percentatges amb `groupby()` i `agg()`.
7. Genera i exporta el panell gràfic amb `matplotlib.pyplot`.
8. Executa una prova HTTP real de **POST → GET → DELETE → GET 404**, comprovant el total inicial i final.

### Tractament dels valors absents

| Variable | Valors desconeguts | Tractament |
| --- | ---: | --- |
| `age` | **263** | Es mantenen com a nuls; s'ometen de l'histograma. |
| `fare` | **1** | Es conserva el valor nul; no s'inventa cap tarifa. |
| Variables de l'agrupació | Segons el registre | Només s'exclouen de l'agrupació les files que no disposen de classe, sexe o supervivència. |

**Criteri adoptat:** no substituir dades desconegudes per zero, perquè alteraria la interpretació estadística.

## 7. Resultats de l'anàlisi i gràfics

### 7.1. Taxa de supervivència per classe i sexe

| Classe | Sexe | Passatgers | Supervivents | Taxa de supervivència |
| --- | --- | ---: | ---: | ---: |
| 1a | Dones | 144 | 139 | **96,53 %** |
| 1a | Homes | 179 | 61 | **34,08 %** |
| 2a | Dones | 106 | 94 | **88,68 %** |
| 2a | Homes | 171 | 25 | **14,62 %** |
| 3a | Dones | 216 | 106 | **49,07 %** |
| 3a | Homes | 493 | 75 | **15,21 %** |
| **Total** | **Tots** | **1.309** | **500** | **38,20 %** |

**Interpretació descriptiva:** dins d'aquest dataset, la supervivència és més elevada entre les dones que entre els homes en les tres classes. També s'observen diferències importants entre classes. Aquestes xifres descriuen les dades disponibles; per si soles no demostren causalitat.

### 7.2. Panell visual exportat

![Panell d'anàlisi del Titanic: supervivència per classe i sexe, i distribució de les edats](resultats/panell_titanic.png)

**Fitxer:** [`resultats/panell_titanic.png`](resultats/panell_titanic.png)

El panell conté:

- **Gràfic de barres agrupades:** percentatge de supervivència per classe, distingint dones i homes, amb eixos i llegenda.
- **Histograma d'edats:** distribució de les edats disponibles, agrupades en intervals de cinc anys.

La imatge es genera en executar `client.py` i es guarda a la carpeta `resultats/`. **El dashboard mostra el PNG existent:** el botó d'actualització web no recalcula automàticament els gràfics amb Python.

## 8. Interfície web interactiva

Accés local: **<http://127.0.0.1:8000/dashboard>**

El dashboard està desenvolupat amb **HTML, CSS i JavaScript sense frameworks externs**. Els fitxers es mantenen separats per facilitar-ne el manteniment i la defensa tècnica.

| Funcionalitat | Com funciona |
| --- | --- |
| **Targetes KPI** | Consulta el servidor i calcula registres, supervivents i taxa a partir de les dades actuals. |
| **Directori** | Obté els passatgers des de `GET /elements`. |
| **Filtres combinables** | Nom, classe i sexe; possibilitat de restablir-los. |
| **Paginació** | 12, 24 o 50 registres per pàgina; botons Anterior/Següent. |
| **Fitxa individual** | Mostra els 15 camps retornats per `GET /elements/{id}` en una finestra modal. |
| **Nou passatger** | Envia un JSON mitjançant `POST /elements` i mostra els errors de validació. |
| **Exportar CSV** | Recupera **totes** les coincidències de la cerca aplicada, independentment de la pàgina visible. |
| **Estat i notificacions** | Mostra connexió, càrregues, confirmacions i incidències. |
| **Guia API** | Resumeix els endpoints i enllaça amb Swagger. |

### Particularitats de l'exportació CSV

- Inclou les **15 columnes** retornades per l'API.
- Respecta els **filtres aplicats** abans de prémer «Exportar CSV».
- Descarrega totes les pàgines necessàries amb `limit=100`.
- Utilitza **UTF-8 amb BOM** i separador `;`, adequat per a Excel amb configuració regional catalana.
- Escapa cometes i tracta els camps textuals que podrien interpretar-se com a fórmules en un full de càlcul.

**Exemple verificat:** filtre *1a classe + dones* → **144 passatgeres** en el CSV, encara que la taula només mostri una pàgina cada vegada.

## 9. Proves i verificació

### 9.1. Proves automatitzades de servidor

Les proves es troben a [`tests/test_api.py`](tests/test_api.py) i utilitzen `pytest` amb `FastAPI TestClient`.

Per instal·lar les dependències opcionals de prova i executar-les a Windows:

```powershell
& ".\.venv\Scripts\python.exe" -m pip install -r requirements-dev.txt
& ".\.venv\Scripts\python.exe" -m pytest -q
```

`requirements-dev.txt` ja inclou `requirements.txt`, a més de `pytest` i `httpx`.

**Cobertura funcional de les 8 proves:**

| Prova | Què verifica |
| --- | --- |
| Informació general | `GET /` i total original. |
| Paginació | `skip`, `limit` i nombre de registres retornats. |
| Filtres | Primera classe + dones: **144** coincidències. |
| Cerca | Cognom `Allison`: **4** coincidències. |
| Consulta per ID | Dades d'un passatger i error `404`. |
| Validacions | Paràmetres i cossos incorrectes: `422`. |
| Cicle d'alta i baixa | `POST 201` → `GET 200` → `DELETE 200` → `GET/DELETE 404`. |
| Recursos web | Dashboard, CSS, JavaScript, PNG i Swagger disponibles. |

Les proves REST mantenen independents els registres de prova i restauren les dades en memòria en acabar cada test.

### 9.2. Prova del client real

**A diferència dels tests del servidor**, l'execució de `client.py` necessita Uvicorn en marxa, perquè les peticions es fan amb la biblioteca `requests` a través d'HTTP real.

Resultat funcional comprovat durant el desenvolupament:

```text
Passatgers descarregats: 1309
Columnes rebudes: 15
Edats desconegudes: 263
Preus desconeguts: 1
Panell de gràfics guardat a: .../resultats/panell_titanic.png
POST correcte (201).
GET correcte (200).
DELETE correcte (200).
GET correcte (404).
Total inicial: 1309
Total final: 1309
```

La sortida anterior és un **resum dels missatges comprovats**, no una transcripció literal completa del terminal.

### 9.3. Comprovacions manuals de la interfície

- Fitxa del passatger amb ID `0`: tots els camps i valors opcionals visibles.
- Creació d'un passatger fictici des del formulari i consulta posterior de l'ID assignat.
- Eliminació del registre fictici i retorn al total original de 1.309.
- Exportació CSV amb **144 registres** en aplicar els filtres de primera classe i sexe femení.
- Formulari amb nom obligatori buit: el navegador impedeix enviar-lo.

## 10. Estructura del repositori

```text
titanic-data-explorer-fastapi/
├── main.py                    # FastAPI: rutes, models i gestió en memòria
├── client.py                  # requests, Pandas, Matplotlib i prova HTTP
├── requirements.txt          # Dependències d'execució
├── requirements-dev.txt      # Dependències de proves (pytest, httpx)
├── README.md                 # Instal·lació, arquitectura i documentació
├── .gitignore                # Exclusions de Git
├── data/
│   └── titanic3.csv          # Dataset original
├── resultats/
│   └── panell_titanic.png    # Visualització exportada
├── tests/
│   └── test_api.py           # 8 proves automatitzades
└── web/
    ├── dashboard.html        # Estructura de la interfície
    └── static/
        ├── styles.css        # Disseny adaptable
        └── dashboard.js      # fetch, filtres, CSV, modals i formulari
```

La carpeta `.venv/`, els fitxers `.env`, les memòries cau i els fitxers temporals **no formen part del repositori**, gràcies a `.gitignore`.

## 11. Relació amb els criteris d'avaluació

| Àmbit de la rúbrica | Evidència al projecte |
| --- | --- |
| **Arquitectura del servidor (20 %)** | [`main.py`](main.py): organització de rutes, càrrega del CSV, estructura REST i documentació OpenAPI. |
| **Validació i operacions CRUD requerides (30 %)** | Models Pydantic, `GET`/`POST`/`DELETE`, identificadors estables i comprovació dels codis `201`, `404` i `422`. |
| **Client HTTP i paginació (25 %)** | [`client.py`](client.py): `requests`, `skip`/`limit`, descàrrega completa, DataFrame i proves HTTP. |
| **Anàlisi i visualització (25 %)** | Agrupacions Pandas i [`panell_titanic.png`](resultats/panell_titanic.png) amb dos gràfics etiquetats. |

El **dashboard interactiu**, l'exportació CSV i les **proves automatitzades** són ampliacions complementàries. No substitueixen cap dels requisits principals.

## 12. Limitacions i possibles ampliacions

| Limitació actual | Explicació / possible evolució |
| --- | --- |
| **Sense persistència permanent** | Les altes i baixes es guarden en memòria. En reiniciar Uvicorn es torna a carregar el CSV. Es podria incorporar SQLite o una altra base de dades. |
| **Sense edició de registres** | No s'han implementat `PUT`/`PATCH`; es podrien afegir com a extensió del CRUD. |
| **PNG estàtic** | El gràfic es regenera executant `client.py`, no en cada consulta al dashboard. |
| **Sense autenticació** | Projecte acadèmic pensat per a ús local, no per exposar operacions d'escriptura en un servidor públic. |
| **No és un desplegament públic** | GitHub allotja el codi i els fitxers, però no executa FastAPI. |

### Resolució de problemes habituals

| Símptoma | Comprovació recomanada |
| --- | --- |
| `WinError 10061` en executar `client.py` | Inicia primer Uvicorn i deixa'l en marxa. |
| `/dashboard` retorna `404` | Comprova que executis `main.py` des de la carpeta correcta i que existeixi `web/dashboard.html`. |
| Falta el gràfic | Comprova `resultats/panell_titanic.png` i executa `client.py` amb el servidor actiu. |
| No s'importa un mòdul de Python | Instal·la `requirements.txt` amb el Python de `.venv`. |
| El total torna a 1.309 després d'un reinici | És el comportament previst: el servidor torna a carregar el CSV original. |

## 13. Guia per a la defensa oral

**Recorregut recomanat de demostració (5–7 minuts, orientatiu):**

1. **Presentar l'arquitectura:** explicar què fa `main.py`, què fa `client.py` i com es comunica el dashboard amb l'API.
2. **Mostrar Swagger:** executar `GET /`, `GET /elements?limit=5` i un filtre combinat.
3. **Explicar Pydantic:** mostrar els camps obligatoris i un exemple de resposta `422` sense alterar dades.
4. **Ensenyar la fitxa web:** consultar un passatger mitjançant `GET /elements/{id}`.
5. **Presentar Pandas i Matplotlib:** descriure `pd.to_numeric`, `dropna`, `groupby` i els dos gràfics exportats.
6. **Mostrar les proves HTTP:** explicar el cicle de creació, consulta i eliminació d'un passatger fictici.
7. **Tancar amb les limitacions:** emmagatzematge en memòria, absència de `PUT/PATCH` i diferència entre gràfics estàtics i estadístiques en directe.

### Preguntes que convé saber respondre

<details>
<summary><strong>Per què fem servir skip i limit?</strong></summary>

Per recuperar les dades en blocs controlats. El servidor aplica la paginació i el client repeteix les consultes fins que ha descarregat tots els registres.

</details>

<details>
<summary><strong>Quina diferència hi ha entre requests i fetch?</strong></summary>

`requests` és la biblioteca Python que utilitza el client independent. `fetch()` és l'API del navegador que permet al JavaScript del dashboard consultar el mateix servidor.

</details>

<details>
<summary><strong>Per què utilitzem Pydantic?</strong></summary>

Per validar les dades rebudes i definir els esquemes de les respostes. FastAPI utilitza aquests models per generar documentació OpenAPI i retornar errors `422` quan una petició no és vàlida.

</details>

<details>
<summary><strong>Per què no substituïm les edats desconegudes per zero?</strong></summary>

Perquè zero seria una edat concreta, no una dada desconeguda. Mantenir els nuls evita distorsionar l'histograma i altres càlculs.

</details>

<details>
<summary><strong>Per què els passatgers creats desapareixen en reiniciar el servidor?</strong></summary>

Perquè es guarden en un diccionari de Python a la memòria del procés. En arrencar de nou, `main.py` reconstrueix aquest diccionari a partir de `titanic3.csv`.

</details>

---

<div align="center">

**Titanic Data Explorer — Pràctica avaluable de Programació d'Intel·ligència Artificial**

Desenvolupat com a projecte acadèmic amb **Python · FastAPI · Pydantic · requests · Pandas · Matplotlib · HTML · CSS · JavaScript**.

**Repositori:** [github.com/IevgenSoloviov/titanic-data-explorer-fastapi](https://github.com/IevgenSoloviov/titanic-data-explorer-fastapi)

</div>
