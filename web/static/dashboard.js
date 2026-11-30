"use strict";

// Titanic Data Explorer: la interfície consumeix exclusivament l'API de FastAPI.
const API = window.location.origin;
const MAXIM_API = 100;
const NUMEROS = new Intl.NumberFormat("ca-ES");
const ob = (id) => document.getElementById(id);

let paginaActual = 0;
let midaPagina = 12;
let totalCoincidencies = 0;
let filtres = { search: "", pclass: "", sex: "" };
let peticioTaula = null;
let temporitzadorNotificacio = null;

const dadesFitxa = [
    ["ID", "id"], ["Nom complet", "name"],
    ["Classe", "pclass"], ["Supervivència", "survived"],
    ["Sexe", "sex"], ["Edat", "age"],
    ["Germans / parella", "sibsp"], ["Pares / fills", "parch"],
    ["Bitllet", "ticket"], ["Tarifa", "fare"],
    ["Cabina", "cabin"], ["Port d'embarcament", "embarked"],
    ["Bot salvavides", "boat"], ["Número de cos", "body"],
    ["Origen / destinació", "home.dest"]
];

function detallsError(resposta, dades) {
    if (Array.isArray(dades?.detail)) {
        const errors = dades.detail.map((item) => {
            const camp = item.loc?.at(-1) ?? "camp";
            return `${camp}: ${item.msg}`;
        });
        return `Error ${resposta.status}. ${errors.join(" · ")}`;
    }
    return typeof dades?.detail === "string"
        ? dades.detail
        : `Error HTTP ${resposta.status}`;
}

async function consultarAPI(ruta, opcions = {}) {
    const resposta = await fetch(`${API}${ruta}`, {
        cache: "no-store",
        ...opcions
    });
    const dades = await resposta.json().catch(() => null);
    if (!resposta.ok) {
        throw new Error(detallsError(resposta, dades));
    }
    return dades;
}

function notificar(missatge, esError = false) {
    const caixa = ob("notificacio");
    if (temporitzadorNotificacio) clearTimeout(temporitzadorNotificacio);
    caixa.textContent = missatge;
    caixa.classList.toggle("error", esError);
    caixa.hidden = false;
    temporitzadorNotificacio = setTimeout(() => { caixa.hidden = true; }, 5200);
}

function mostrarEstatAPI(connectada) {
    const element = ob("estat-api");
    element.textContent = connectada ? "● API connectada" : "● Error de connexió";
    element.classList.toggle("error", !connectada);
}

// Els KPIs es calculen amb els registres actuals, paginats de 100 en 100.
async function carregarEstadistiques() {
    const info = await consultarAPI("/");
    const total = info.total_registres;
    let comptats = 0;
    let supervivents = 0;
    while (comptats < total) {
        const pagina = await consultarAPI(`/elements?skip=${comptats}&limit=${MAXIM_API}`);
        if (!pagina.resultats.length) throw new Error("Descàrrega estadística incompleta.");
        supervivents += pagina.resultats.filter((p) => p.survived === 1).length;
        comptats += pagina.resultats.length;
    }
    ob("total").textContent = NUMEROS.format(total);
    ob("supervivents").textContent = NUMEROS.format(supervivents);
    ob("taxa").textContent = (total === 0 ? 0 : 100 * supervivents / total)
        .toLocaleString("ca-ES", { minimumFractionDigits: 1, maximumFractionDigits: 1 }) + " %";
    mostrarEstatAPI(true);
}

function llegirFiltres() {
    return {
        search: ob("cerca").value.trim(),
        pclass: ob("classe").value,
        sex: ob("sexe").value
    };
}

function parametresConsulta(offset, limit, filtre) {
    const params = new URLSearchParams({ skip: String(offset), limit: String(limit) });
    if (filtre.search) params.set("search", filtre.search);
    if (filtre.pclass) params.set("pclass", filtre.pclass);
    if (filtre.sex) params.set("sex", filtre.sex);
    return params;
}

function afegirCelda(fila, valor) {
    const celda = document.createElement("td");
    celda.textContent = valor;
    fila.appendChild(celda);
    return celda;
}

function valorEdat(edat) {
    return edat == null ? "—" : Number(edat).toLocaleString("ca-ES", { maximumFractionDigits: 2 }) + " anys";
}

function mostrarPassatgers(passatgers) {
    const cos = ob("files-passatgers");
    cos.replaceChildren();
    if (!passatgers.length) {
        const fila = document.createElement("tr");
        const celda = afegirCelda(fila, "No s'han trobat registres amb aquests filtres.");
        celda.colSpan = 7;
        cos.appendChild(fila);
        return;
    }

    for (const p of passatgers) {
        const fila = document.createElement("tr");
        fila.dataset.id = p.id;
        fila.tabIndex = 0;
        fila.setAttribute("aria-label", `Obrir fitxa de ${p.name}`);
        fila.addEventListener("click", () => obrirFitxa(p.id));
        fila.addEventListener("keydown", (event) => {
            if (event.target === fila && (event.key === "Enter" || event.key === " ")) {
                event.preventDefault();
                obrirFitxa(p.id);
            }
        });
        afegirCelda(fila, p.id);
        afegirCelda(fila, p.name ?? "—");
        afegirCelda(fila, `${p.pclass}a classe`);
        afegirCelda(fila, p.sex === "female" ? "Dona" : "Home");
        afegirCelda(fila, valorEdat(p.age));

        const estat = document.createElement("td");
        const etiqueta = document.createElement("span");
        etiqueta.className = `pill ${p.survived === 1 ? "si" : "no"}`;
        etiqueta.textContent = p.survived === 1 ? "Sí" : "No";
        estat.appendChild(etiqueta);
        fila.appendChild(estat);

        const accio = document.createElement("td");
        const boto = document.createElement("button");
        boto.type = "button";
        boto.className = "btn-link";
        boto.textContent = "Veure fitxa ↗";
        boto.setAttribute("aria-label", `Veure fitxa del passatger ${p.id}`);
        boto.addEventListener("click", (event) => {
            event.stopPropagation();
            obrirFitxa(p.id);
        });
        accio.appendChild(boto);
        fila.appendChild(accio);
        cos.appendChild(fila);
    }
}

function controlarPaginacio() {
    const totalPagines = Math.max(1, Math.ceil(totalCoincidencies / midaPagina));
    const inici = totalCoincidencies === 0 ? 0 : paginaActual * midaPagina + 1;
    const final = Math.min((paginaActual + 1) * midaPagina, totalCoincidencies);
    ob("informacio-pagina").textContent =
        `${NUMEROS.format(inici)}–${NUMEROS.format(final)} de ${NUMEROS.format(totalCoincidencies)} · Pàgina ${paginaActual + 1} de ${totalPagines}`;
    ob("anterior").disabled = paginaActual === 0;
    ob("seguent").disabled = paginaActual + 1 >= totalPagines;
}

// Cancelem la petició anterior per evitar taules desactualitzades en navegar ràpidament.
async function carregarTaula() {
    if (peticioTaula) peticioTaula.abort();
    const controlador = new AbortController();
    peticioTaula = controlador;
    ob("estat-taula").textContent = "Carregant registres...";
    ob("anterior").disabled = true;
    ob("seguent").disabled = true;
    ob("error-taula").textContent = "";

    try {
        const params = parametresConsulta(paginaActual * midaPagina, midaPagina, filtres);
        const dades = await consultarAPI(`/elements?${params}`, { signal: controlador.signal });
        if (controlador.signal.aborted) return;
        totalCoincidencies = dades.total_coincidencies;
        // Si la pàgina actual queda buida després d'un canvi, tornem a la primera.
        if (paginaActual > 0 && totalCoincidencies <= paginaActual * midaPagina) {
            paginaActual = 0;
            await carregarTaula();
            return;
        }
        mostrarPassatgers(dades.resultats);
        ob("coincidencies").textContent = NUMEROS.format(totalCoincidencies);
        ob("estat-taula").textContent = `${NUMEROS.format(totalCoincidencies)} passatgers trobats`;
        controlarPaginacio();
    } catch (error) {
        if (error.name === "AbortError") return;
        ob("estat-taula").textContent = "No s'han pogut carregar els registres";
        ob("error-taula").textContent = error.message;
        notificar("Error en consultar la taula: " + error.message, true);
    } finally {
        if (peticioTaula === controlador) peticioTaula = null;
    }
}

function valorDetall(p, camp) {
    const valor = p[camp];
    if (valor == null || valor === "") return "No disponible";
    if (camp === "survived") return valor === 1 ? "Sí, va sobreviure" : "No va sobreviure";
    if (camp === "sex") return valor === "female" ? "Dona" : "Home";
    if (camp === "pclass") return `${valor}a classe`;
    if (camp === "age") return valorEdat(valor);
    if (camp === "fare") return `${Number(valor).toLocaleString("ca-ES", { maximumFractionDigits: 4 })} £`;
    if (camp === "embarked") return ({ C: "Cherbourg (C)", Q: "Queenstown (Q)", S: "Southampton (S)" })[valor] || valor;
    return String(valor);
}

async function obrirFitxa(id) {
    const dialog = ob("modal-detall");
    ob("detall-titol").textContent = `Passatger #${id}`;
    ob("detall-estat").textContent = "Carregant informació...";
    ob("detall-contingut").replaceChildren();
    if (!dialog.open) dialog.showModal();

    try {
        const passatger = await consultarAPI(`/elements/${id}`);
        // No actualitzem la finestra si l'usuari l'ha tancada.
        if (!dialog.open) return;
        ob("detall-titol").textContent = passatger.name;
        ob("detall-estat").textContent = `Identificador únic #${passatger.id} · dades obtingudes mitjançant GET /elements/${id}`;
        const caixa = ob("detall-contingut");
        for (const [etiqueta, camp] of dadesFitxa) {
            const element = document.createElement("div");
            element.className = "detail-item" + (camp === "name" || camp === "home.dest" ? " full" : "");
            const titol = document.createElement("span");
            titol.textContent = etiqueta;
            const valor = document.createElement("strong");
            valor.textContent = valorDetall(passatger, camp);
            element.append(titol, valor);
            caixa.appendChild(element);
        }
    } catch (error) {
        ob("detall-estat").textContent = `No s'ha pogut recuperar el passatger: ${error.message}`;
    }
}

function obrirFormulari() {
    ob("formulari-crear").reset();
    ob("error-crear").textContent = "";
    ob("modal-crear").showModal();
}

async function crearPassatger(event) {
    event.preventDefault();
    const form = ob("formulari-crear");
    const f = new FormData(form);
    const valorOpcional = (nom) => String(f.get(nom) ?? "").trim();
    const passatger = {
        pclass: Number(f.get("pclass")),
        survived: Number(f.get("survived")),
        name: valorOpcional("name"),
        sex: f.get("sex"),
        age: valorOpcional("age") === "" ? null : Number(f.get("age")),
        sibsp: Number(f.get("sibsp")),
        parch: Number(f.get("parch")),
        ticket: valorOpcional("ticket"),
        fare: valorOpcional("fare") === "" ? null : Number(f.get("fare")),
        cabin: valorOpcional("cabin") || null,
        embarked: valorOpcional("embarked") || null
    };
    const desar = ob("desar-passatger");
    desar.disabled = true;
    desar.textContent = "Desant...";
    ob("error-crear").textContent = "";

    try {
        const resultat = await consultarAPI("/elements", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(passatger)
        });
        ob("modal-crear").close();
        notificar(`Passatger creat correctament amb ID ${resultat.id} (HTTP 201).`);
        // Recalculem les targetes i la taula, sense perdre els filtres actuals.
        await Promise.all([carregarEstadistiques(), carregarTaula()]);
        await obrirFitxa(resultat.id);
    } catch (error) {
        ob("error-crear").textContent = error.message;
    } finally {
        desar.disabled = false;
        desar.textContent = "Crear passatger";
    }
}

// Exportació CSV UTF-8 compatible amb Excel en configuració catalana (separador ;).
function valorCSV(valor) {
    if (valor == null) return '""';
    let text = String(valor);
    // Evitem que Excel executi fórmules procedents de camps de text.
    if (typeof valor === "string" && /^[\s\u0000-\u001f]*[=+@\-]/.test(text)) {
        text = "'" + text;
    }
    return '"' + text.replaceAll('"', '""') + '"';
}

async function exportarCSV() {
    const boto = ob("exportar-csv");
    const nomAnterior = boto.textContent;
    boto.disabled = true;
    boto.textContent = "Preparant CSV...";
    const filtresExportacio = { ...filtres };
    try {
        let descarregats = 0;
        let total = null;
        const registres = [];
        do {
            const params = parametresConsulta(descarregats, MAXIM_API, filtresExportacio);
            const dades = await consultarAPI(`/elements?${params}`);
            if (total === null) total = dades.total_coincidencies;
            if (!dades.resultats.length && descarregats < total) {
                throw new Error("Descàrrega CSV incompleta.");
            }
            registres.push(...dades.resultats);
            descarregats += dades.resultats.length;
        } while (descarregats < total);

        if (!registres.length) {
            notificar("No hi ha passatgers per exportar amb els filtres actuals.", true);
            return;
        }

        const columnes = ["id", "pclass", "survived", "name", "sex", "age", "sibsp", "parch", "ticket", "fare", "cabin", "embarked", "boat", "body", "home.dest"];
        const linies = [columnes.map(valorCSV).join(";")];
        for (const p of registres) {
            linies.push(columnes.map((camp) => valorCSV(p[camp])).join(";"));
        }
        const contingut = "\ufeff" + linies.join("\r\n") + "\r\n";
        const fitxer = new Blob([contingut], { type: "text/csv;charset=utf-8" });
        const url = URL.createObjectURL(fitxer);
        const enllac = document.createElement("a");
        enllac.href = url;
        enllac.download = `titanic_passatgers_${new Date().toISOString().slice(0, 10)}.csv`;
        document.body.appendChild(enllac);
        enllac.click();
        enllac.remove();
        setTimeout(() => URL.revokeObjectURL(url), 1000);
        notificar(`CSV exportat amb ${NUMEROS.format(registres.length)} passatgers.`);
    } catch (error) {
        notificar("No s'ha pogut exportar: " + error.message, true);
    } finally {
        boto.textContent = nomAnterior;
        boto.disabled = false;
    }
}

// Controls accessibles: filtres, paginació, modals i actualització.
ob("formulari-filtres").addEventListener("submit", async (event) => {
    event.preventDefault();
    filtres = llegirFiltres();
    paginaActual = 0;
    await carregarTaula();
});
ob("netejar-filtres").addEventListener("click", () => {
    ob("formulari-filtres").reset();
    filtres = { search: "", pclass: "", sex: "" };
    paginaActual = 0;
    carregarTaula();
});
ob("mida-pagina").addEventListener("change", () => {
    midaPagina = Number(ob("mida-pagina").value);
    paginaActual = 0;
    carregarTaula();
});
ob("anterior").addEventListener("click", () => {
    if (paginaActual > 0) { paginaActual -= 1; carregarTaula(); }
});
ob("seguent").addEventListener("click", () => {
    if ((paginaActual + 1) * midaPagina < totalCoincidencies) {
        paginaActual += 1;
        carregarTaula();
    }
});
ob("actualitzar-dades").addEventListener("click", async () => {
    try {
        await Promise.all([carregarEstadistiques(), carregarTaula()]);
        notificar("Dades actualitzades amb les últimes respostes de l'API.");
    } catch (error) {
        mostrarEstatAPI(false);
        notificar("Error d'actualització: " + error.message, true);
    }
});
ob("exportar-csv").addEventListener("click", exportarCSV);
ob("obrir-crear").addEventListener("click", obrirFormulari);
ob("obrir-crear-taula").addEventListener("click", obrirFormulari);
ob("formulari-crear").addEventListener("submit", crearPassatger);

document.querySelectorAll("[data-tancar]").forEach((boto) => {
    boto.addEventListener("click", () => ob(boto.dataset.tancar).close());
});
document.querySelectorAll("dialog.modal").forEach((dialog) => {
    dialog.addEventListener("click", (event) => {
        if (event.target === dialog) dialog.close();
    });
});

async function iniciarDashboard() {
    try {
        await Promise.all([carregarEstadistiques(), carregarTaula()]);
    } catch (error) {
        mostrarEstatAPI(false);
        ob("error-taula").textContent = "Error de connexió amb FastAPI: " + error.message;
    }
}

iniciarDashboard();
