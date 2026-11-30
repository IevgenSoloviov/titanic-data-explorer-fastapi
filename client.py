"""Client HTTP del Titanic: descàrrega, anàlisi, gràfics i prova CRUD."""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import requests


# Configuració comuna de les peticions HTTP (servidor iniciat amb Uvicorn).
URL_API = "http://127.0.0.1:8000"
MIDA_PAGINA = 100
TEMPS_ESPERA = 10


def descarregar_passatgers():
    """Descarrega tots els passatgers mitjançant paginació automàtica."""

    passatgers = []
    skip = 0

    while True:
        resposta = requests.get(
            f"{URL_API}/elements",
            params={"skip": skip, "limit": MIDA_PAGINA},
            timeout=TEMPS_ESPERA
        )
        resposta.raise_for_status()

        dades = resposta.json()
        pagina = dades["resultats"]
        total = dades["total_coincidencies"]

        if not pagina:
            if len(passatgers) < total:
                raise ValueError("La descàrrega ha quedat incompleta.")
            break

        passatgers.extend(pagina)
        skip += len(pagina)

        if len(passatgers) >= total:
            break

    df = pd.DataFrame(passatgers)

    if df.empty:
        raise ValueError("No s'han rebut registres de l'API.")

    if df["id"].duplicated().any():
        raise ValueError("S'han detectat identificadors duplicats.")

    return df


def analitzar_passatgers(df):
    """Neteja les dades i calcula la supervivència per classe i sexe."""

    dades = df.copy()

    # Convertim els tipus sense substituir els valors desconeguts per zero.
    for columna in ["pclass", "survived", "age", "fare"]:
        dades[columna] = pd.to_numeric(dades[columna], errors="coerce")

    dades["sex"] = dades["sex"].astype("string").str.strip().str.lower()

    print("\n--- Valors nuls del dataset ---")
    print(f"Edats desconegudes: {dades['age'].isna().sum()}")
    print(f"Preus desconeguts: {dades['fare'].isna().sum()}")

    # Excloem només les files sense els camps necessaris per a l'agrupació.
    dades_agrupables = dades.dropna(
        subset=["pclass", "sex", "survived"]
    )

    resum = (
        dades_agrupables
        .groupby(["pclass", "sex"])["survived"]
        .agg(total="count", supervivents="sum", taxa="mean")
        .reset_index()
    )

    resum["taxa_pct"] = (resum["taxa"] * 100).round(2)
    resum = resum.drop(columns="taxa")

    print("\n--- Supervivència per classe i sexe ---")
    print(resum.to_string(index=False))

    return dades, resum


def generar_grafics(dades, resum):
    """Genera i desa un panell amb dos gràfics del Titanic."""

    # La ruta es construeix a partir del fitxer, no del directori del terminal.
    carpeta_resultats = Path(__file__).resolve().parent / "resultats"
    carpeta_resultats.mkdir(parents=True, exist_ok=True)

    ruta_imatge = carpeta_resultats / "panell_titanic.png"

    # Creem un panell amb dos gràfics.
    figura, eixos = plt.subplots(1, 2, figsize=(14, 6))

    # Gràfic 1: percentatge de supervivència per classe i sexe.
    classes = [1, 2, 3]
    posicions = range(len(classes))
    amplada = 0.35

    taxes_dones = (
        resum[resum["sex"] == "female"]
        .set_index("pclass")["taxa_pct"]
        .reindex(classes)
    )

    taxes_homes = (
        resum[resum["sex"] == "male"]
        .set_index("pclass")["taxa_pct"]
        .reindex(classes)
    )

    eixos[0].bar(
        [x - amplada / 2 for x in posicions],
        taxes_dones,
        width=amplada,
        label="Dones",
        color="#D977A8"
    )

    eixos[0].bar(
        [x + amplada / 2 for x in posicions],
        taxes_homes,
        width=amplada,
        label="Homes",
        color="#4F86C6"
    )

    eixos[0].set_title("Supervivència per classe i sexe")
    eixos[0].set_xlabel("Classe del passatger")
    eixos[0].set_ylabel("Taxa de supervivència (%)")
    eixos[0].set_xticks(list(posicions))
    eixos[0].set_xticklabels(["1a classe", "2a classe", "3a classe"])
    eixos[0].set_ylim(0, 105)
    eixos[0].legend()
    eixos[0].grid(axis="y", linestyle="--", alpha=0.3)

    # Gràfic 2: distribució de les edats conegudes.
    edats = dades["age"].dropna()

    eixos[1].hist(
        edats,
        bins=range(0, 91, 5),
        color="#4F86C6",
        edgecolor="white"
    )

    eixos[1].set_title("Distribució de les edats")
    eixos[1].set_xlabel("Edat (anys)")
    eixos[1].set_ylabel("Nombre de passatgers")
    eixos[1].grid(axis="y", linestyle="--", alpha=0.3)

    # El PNG es mostra al dashboard; no es recalcula des del navegador.
    figura.suptitle("Anàlisi dels passatgers del Titanic", fontsize=16)
    figura.tight_layout()
    figura.savefig(ruta_imatge, dpi=160, bbox_inches="tight")
    plt.close(figura)

    print(f"\nPanell de gràfics guardat a: {ruta_imatge}")


def provar_post_delete():
    """Comprova la creació i eliminació d'un passatger de prova."""

    print("\n--- Prova de POST i DELETE ---")

    # Després de la prova, aquest total ha de ser el mateix.
    resposta_inicial = requests.get(URL_API, timeout=TEMPS_ESPERA)
    resposta_inicial.raise_for_status()
    total_inicial = resposta_inicial.json()["total_registres"]

    passatger_prova = {
        "pclass": 2,
        "survived": 1,
        "name": "Client, Mr. Prova Automatica",
        "sex": "male",
        "age": 25,
        "sibsp": 0,
        "parch": 0,
        "ticket": "TEST-CLIENT-001",
        "fare": 30.0,
        "cabin": None,
        "embarked": "S"
    }

    # POST: creem un passatger mitjançant una petició HTTP.
    resposta_post = requests.post(
        f"{URL_API}/elements",
        json=passatger_prova,
        timeout=TEMPS_ESPERA
    )
    resposta_post.raise_for_status()

    if resposta_post.status_code != 201:
        raise ValueError("El POST no ha retornat el codi 201.")

    id_creat = resposta_post.json()["id"]
    print(f"POST correcte (201). Passatger creat amb ID {id_creat}.")

    try:
        # GET: comprovem que el passatger creat es pot consultar.
        resposta_get = requests.get(
            f"{URL_API}/elements/{id_creat}",
            timeout=TEMPS_ESPERA
        )
        resposta_get.raise_for_status()

        if resposta_get.json()["ticket"] != passatger_prova["ticket"]:
            raise ValueError("Les dades del passatger no coincideixen.")

        print(f"GET correcte (200). Passatger {id_creat} verificat.")

    finally:
        # El bloc finally intenta eliminar el registre encara que falli el GET.
        resposta_delete = requests.delete(
            f"{URL_API}/elements/{id_creat}",
            timeout=TEMPS_ESPERA
        )
        resposta_delete.raise_for_status()

        if resposta_delete.status_code != 200:
            raise ValueError("El DELETE no ha retornat el codi 200.")

        print(f"DELETE correcte (200). Passatger {id_creat} eliminat.")

    # Verifiquem que el registre eliminat ja no existeix.
    resposta_final_get = requests.get(
        f"{URL_API}/elements/{id_creat}",
        timeout=TEMPS_ESPERA
    )

    if resposta_final_get.status_code != 404:
        raise ValueError("El passatger eliminat encara existeix.")

    print("GET correcte (404). El passatger ja no existeix.")

    # Comprovem que el nombre de registres torna al valor inicial.
    resposta_final = requests.get(URL_API, timeout=TEMPS_ESPERA)
    resposta_final.raise_for_status()
    total_final = resposta_final.json()["total_registres"]

    if total_final != total_inicial:
        raise ValueError("El nombre de registres ha canviat.")

    print(f"Total inicial: {total_inicial}")
    print(f"Total final: {total_final}")
    print("Prova POST/DELETE completada correctament.")


def main():
    """Orquestra les consultes, l'anàlisi i la prova HTTP del client."""

    print("Iniciant la descàrrega de passatgers...")

    try:
        df = descarregar_passatgers()

        print(f"Passatgers descarregats: {len(df)}")
        print(f"Columnes rebudes: {len(df.columns)}")

        print("\nPrimers cinc passatgers:")
        print(
            df[["id", "name", "pclass", "sex", "survived"]]
            .head(5)
            .to_string(index=False)
        )

        # 1. Neteja i càlcul de les estadístiques.
        dades_netes, resum_supervivencia = analitzar_passatgers(df)

        # 2. Generació del PNG que consulta el dashboard.
        generar_grafics(dades_netes, resum_supervivencia)

        # 3. Verificació HTTP real amb un passatger fictici.
        provar_post_delete()

    except (requests.exceptions.RequestException, ValueError, KeyError) as error:
        print(f"Error durant l'execució del client: {error}")


if __name__ == "__main__":
    main()
