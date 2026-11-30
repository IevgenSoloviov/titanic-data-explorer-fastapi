"""Proves automatitzades de FastAPI; el client.py continua usant requests real."""

import pytest
from fastapi.testclient import TestClient

import main


@pytest.fixture(autouse=True)
def restaurar_dades():
    """Evita que les proves de creació/eliminació alterin altres proves."""
    originals = dict(main.elements)
    id_original = main.seguent_id
    yield
    main.elements.clear()
    main.elements.update(originals)
    main.seguent_id = id_original


client = TestClient(main.app)


def test_portada_i_total_original():
    resposta = client.get("/")
    assert resposta.status_code == 200
    assert resposta.json()["total_registres"] == 1309


def test_paginacio_de_cinc_passatgers():
    resposta = client.get("/elements", params={"skip": 0, "limit": 5})
    assert resposta.status_code == 200
    dades = resposta.json()
    assert dades["total_coincidencies"] == 1309
    assert len(dades["resultats"]) == 5
    assert [p["id"] for p in dades["resultats"]] == [0, 1, 2, 3, 4]


def test_filtres_de_classe_i_sexe():
    dades = client.get("/elements", params={"pclass": 1, "sex": "female"}).json()
    assert dades["total_coincidencies"] == 144
    assert all(p["pclass"] == 1 and p["sex"] == "female" for p in dades["resultats"])
    # La segona pàgina ha de contenir els 44 registres restants.
    segona = client.get(
        "/elements", params={"pclass": 1, "sex": "female", "skip": 100, "limit": 100}
    )
    assert segona.status_code == 200
    assert len(segona.json()["resultats"]) == 44


def test_cerca_per_nom():
    dades = client.get("/elements", params={"search": "Allison"}).json()
    assert dades["total_coincidencies"] == 4
    # La cerca no distingeix majúscules de minúscules.
    assert client.get("/elements", params={"search": "allison"}).json()["total_coincidencies"] == 4


def test_get_i_404():
    passatger = client.get("/elements/0")
    assert passatger.status_code == 200
    assert passatger.json()["name"] == "Allen, Miss. Elisabeth Walton"
    assert "home.dest" in passatger.json()
    assert client.get("/elements/99999").status_code == 404


def test_validacio_422():
    assert client.get("/elements", params={"limit": 101}).status_code == 422
    assert client.get("/elements/no-es-enter").status_code == 422
    resposta = client.post("/elements", json={
        "pclass": 4, "survived": 1, "name": "Prova",
        "sex": "robot", "age": -5, "ticket": "ERROR"
    })
    assert resposta.status_code == 422
    camps_invalids = {error["loc"][-1] for error in resposta.json()["detail"]}
    assert {"pclass", "sex", "age"} <= camps_invalids
    assert len(main.elements) == 1309


def test_creacio_consulta_eliminacio():
    passatger_prova = {
        "pclass": 2, "survived": 1, "name": "Prova, Mr. Test Automatitzat",
        "sex": "male", "age": 30, "sibsp": 0, "parch": 0,
        "ticket": "TEST-PYTEST-001", "fare": 25.5,
        "cabin": None, "embarked": "S"
    }
    creada = client.post("/elements", json=passatger_prova)
    assert creada.status_code == 201
    id_creat = creada.json()["id"]
    assert id_creat == 1309
    assert client.get(f"/elements/{id_creat}").json()["ticket"] == "TEST-PYTEST-001"
    eliminada = client.delete(f"/elements/{id_creat}")
    assert eliminada.status_code == 200
    assert eliminada.json()["total_registres"] == 1309
    assert client.get(f"/elements/{id_creat}").status_code == 404
    assert client.delete(f"/elements/{id_creat}").status_code == 404


def test_dashboard_i_recursos_estatics():
    html = client.get("/dashboard")
    assert html.status_code == 200
    assert "Titanic Data Explorer" in html.text
    assert client.get("/static/styles.css").status_code == 200
    assert client.get("/static/dashboard.js").status_code == 200
    assert client.get("/resultats/panell_titanic.png").status_code == 200
    assert client.get("/docs").status_code == 200
