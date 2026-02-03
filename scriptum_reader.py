
"""
Analizador de textos (versión base)


Que hace:
- Analiza un archivo de texto (.txt/.md/.py/.csv/.log, etc.) o una carpeta completa
- Cuenta: líneas, palabras, caracteres
- Calcula top palabras más frecuentes (limpiando signos básicos)
- Genera un reporte opcional en .txt

Requisitos:
- Python 3.10+
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from collections import Counter
from utils import dividir_en_parrafos, STOPWORDS_ES

import re

@dataclass(frozen=True)
class PerfilEditorial:
    nombre: str
    score_min: float
    score_max: float | None
    penaliza_cortos_factor: float     # cuánto castiga si el párrafo es corto
    min_palabras_estructura: int      # debajo de esto se considera "estructura/corto"
    excluye_estructura: bool          # si True, estructura nunca entra al ranking
    min_palabras_contenido: int       # filtro extra para evitar fragmentos demasiado cortos

PERFILES = {
    "lector": PerfilEditorial(
        nombre="lector",
        score_min=0.10,
        score_max=0.15,
        penaliza_cortos_factor=0.6,
        min_palabras_estructura=8,
        excluye_estructura=False,
        min_palabras_contenido=0
    ),
    "editor": PerfilEditorial(
        nombre="editor",
        score_min=0.20,
        score_max=0.25,
        penaliza_cortos_factor=0.4,
        min_palabras_estructura=10,
        excluye_estructura=True,
        min_palabras_contenido=10
    ),
    "académico": PerfilEditorial(
        nombre="académico",
        score_min=0.30,
        score_max=None,
        penaliza_cortos_factor=0.2,
        min_palabras_estructura=12,
        excluye_estructura=True,
        min_palabras_contenido=12
    ),
}

@dataclass
class ResultadoArchivo:
    ruta: Path
    lineas: int
    palabras: int
    caracteres: int
    top_palabras: list[tuple[str, int]]



# =========================
# Utilidades
# =========================

PALABRA_RE = re.compile(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9']+")

EXTENSIONES_TEXTO_DEFAULT = {
    ".txt", ".md", ".py", ".csv", ".log", ".json", ".yaml", ".yml"
}


def leer_texto(ruta: Path, encoding: str = "utf-8") -> str:
    """
    Lee texto con UTF-8 por defecto
    Si el archivo tiene caracteres raros, intenta fallback con 'latin-1'.
    """
    try:
        return ruta.read_text(encoding=encoding, errors="strict")
    except UnicodeDecodeError:
        # fallback seguro para no reventar el programa
        return ruta.read_text(encoding="latin-1", errors="replace")
    

def contar_lineas(texto: str) -> int:
    # splitlines() cuenta líneas sin complicarse por \n final
    return len(texto.splitlines())


def extraer_palabras(texto: str) -> list[str]:
    # Extrae "tokens" tipo palabras (incluye tildes/ñ y números)
    return PALABRA_RE.findall(texto)


def analizar_texto(texto: str, top_n: int = 10) -> tuple[int, int, int, list[tuple[str, int]]]:
    lineas = contar_lineas(texto)
    palabras_lista = extraer_palabras(texto)
    palabras = len(palabras_lista)
    caracteres = len(texto)

    # Normalización: minúsculas
    STOPWORDS_ES = {
        "de","la","que","el","en","y","a","los","del","se","las","por","un","para","con","no",
        "una","su","al","lo","como","más","pero","sus","le","ya","o","este","sí","porque","esta",
        "entre","cuando","muy","sin","sobre","también","me","hasta","hay","donde","quien","desde",
        "todo","nos","durante","todos","uno","les","ni","contra","otros","ese","eso","ante","ellos",
        "e","esto","mí","antes","algunos","qué","unos","yo","otro","otras","otra","él","tanto","esa",
        "estos","mucho","quienes","nada","muchos","cual","poco","ella","estar","estas","algunas",
        "algo","nosotros","mi","mis","tú","te","ti","tu","tus","ellas","nosotras","vosotros",
        "vosotras","os","mío","mía","míos","mías","tuyo","tuya","tuyos","tuyas","suyo","suya",
        "suyos","suyas","han","pues","nuestra","cada","vez","puede","sólo","lector","tan","sido",
        "etc","esos","tuvo","pueda","fue,","bien","son","sin","todavía","mismo","aún","ser","gran",
        "dos","parte","sino","menos"
    }

    contador = Counter(
        p.lower() 
        for p in palabras_lista
        if len(p) >= 3 and p.lower() not in STOPWORDS_ES
    )

    top_palabras = contador.most_common(top_n)
    return lineas, palabras, caracteres, top_palabras


def metricas_parrafo(parrafo: str, stopwords: set[str], perfil: PerfilEditorial) -> dict:
    tokens = [t.lower() for t in PALABRA_RE.findall(parrafo)]
    total = len(tokens)

    if total == 0:
        return {"palabras": 0, "densidad": 0.0, "diversidad": 0.0, "score": 0.0, "top": [], "tipo": "vacio"}

    contenido = [t for t in tokens if len(t) >= 3 and t not in stopwords]

    diversidad = (len(set(contenido)) / len(contenido)) if contenido else 0.0                 # menos repetición = más alto
    densidad = (len(contenido) / total)                   # más “contenido” = más alto
    top = Counter(contenido).most_common(5)

    score = 0.6 * densidad + 0.4 * diversidad

    tipo = "contenido"
    if total < perfil.min_palabras_estructura:
        score *= perfil.penaliza_cortos_factor     # penaliza, pero no aniquila
        tipo = "estructura" if perfil.excluye_estructura else"corto"

    return {
        "palabras": total,
        "densidad": densidad,
        "diversidad": diversidad,
        "score": score,
        "top": top,
        "tipo": tipo
    }

    



# =========================
# Análisis por archivo/carpeta
# =========================

def analizar_archivo(ruta: Path, top_n: int = 10) -> ResultadoArchivo: 
    texto = leer_texto(ruta)
    lineas, palabras, caracteres, top_palabras = analizar_texto(texto, top_n=top_n)
    return ResultadoArchivo(
        ruta=ruta,
        lineas=lineas,
        palabras=palabras,
        caracteres=caracteres,
        top_palabras=top_palabras
    )


def listar_archivos_texto(
        carpeta: Path,
        extensiones: set[str] | None = None
) -> list[Path]:
    extensiones = extensiones or EXTENSIONES_TEXTO_DEFAULT

    archivos: list[Path] = []
    for p in carpeta.rglob("*"):
        if p.is_file() and p.suffix.lower() in extensiones:
            archivos.append(p)


    # Ordena por ruta para consistencia
    return sorted(archivos)



def analizar_carpeta(
        carpeta: Path,
        top_n: int = 10,
        extensiones: set[str] | None = None
) -> list[ResultadoArchivo]:
    archivos = listar_archivos_texto(carpeta, extensiones=extensiones)
    resultados: list[ResultadoArchivo] = []

    for f in archivos:
        try:
            resultados.append(analizar_archivo(f, top_n=top_n))
        except Exception as e:
            # No mata el análisis completo por 1 archivo roto
            print(f"[AVISO] No se pudo analizar: {f} -> {e}")

    return resultados

# UMBRAL_EDITORIAL:
# 0.10–0.15  → lector
# 0.20–0.25  → editor
# >0.30      → filtro académico duro


def seleccionar_parrafos(texto: str, stopwords: set[str], n: int = 5, modo: str = "lector"):
    perfil = PERFILES.get(modo, PERFILES["lector"])
    
    parrafos = dividir_en_parrafos(texto)
    evaluados = []

    for i, p in enumerate(parrafos, start=1):
        m = metricas_parrafo(p, stopwords, perfil)

        # 🔍 filtro por estructur (solo si el perfil lo pide
        if perfil.excluye_estructura and m["tipo"] == "estructura":
            continue
        
        # Filtro de mínimo de palabras (solo si el perfil lo pide)
        if perfil.min_palabras_contenido and m["palabras"] < perfil.min_palabras_contenido:
            continue
        

        evaluados.append((i, p, m))

    mas_densos = sorted(evaluados, key=lambda x: x[2]["score"], reverse=True)[:n]
    mas_repetitivos = sorted(evaluados, key=lambda x: x[2]["diversidad"])[:n]   # diversidad baja = repetición alta


    return mas_densos, mas_repetitivos, perfil


# =========================
# Reporte
# =========================


def formatear_resultado(res: ResultadoArchivo) -> str:
    top = ", ".join([f"{pal}({cnt})" for pal, cnt in res.top_palabras]) if res.top_palabras else "-"
    return (
        f"Archivo: {res.ruta}\n"
        f"  Líneas     : {res.lineas}\n"
        f"  Palabras   : {res.palabras}\n"
        f"  Caracteres : {res.caracteres}\n"
        f"  Top palabras: {top}\n"
    )

def resumen_global(resultados: list[ResultadoArchivo]) -> str:
    total_lineas = sum(r.lineas for r in resultados)
    total_palabras = sum(r.palabras for r in resultados)
    total_caracteres = sum(r.caracteres for r in resultados)

    return (
        "=== RESUMEN GLOBAL ===\n"
        f"Archivos analizados: {len(resultados)}\n"
        f"Total líneas       : {total_lineas}\n"
        f"Total palabras     : {total_palabras}\n"
        f"Total caracteres   : {total_caracteres}\n"
    )

def guardar_reporte(ruta_salida: Path, contenido: str) -> None:
    ruta_salida.parent.mkdir(parents=True, exist_ok=True)
    ruta_salida.write_text(contenido, encoding="utf-8")


def preview(parrafo: str, max_chars: int = 240) -> str:
    p = " ".join(parrafo.split())
    return (p[:max_chars] + "…") if len(p) > max_chars else p


def imprimir_seleccion(titulo, lista, umbral=0.25, modo="mayor"):
    print(f"\n=== {titulo} ===")
    impresos = 0
    for idx, p, m in lista:
        if modo == "mayor" and m["score"] < umbral:
            continue
        if modo == "menor" and m["score"] > umbral:
            continue
        impresos += 1

        top_str = ", ".join([f"{w}({c})" for w, c in m["top"]]) if m["top"] else "-"
        print(f"\nP{idx} | palabras:{m['palabras']} | densidad:{m['densidad']} | diversidad:{m['diversidad']}")
        print(f"Top: {top_str}")
        print(f"score:{m['score']:.3f}")
        print(f"Vista: {preview(p)}")

    if impresos == 0:
        print(f"(No hubo resultados con el filtro: modo='{modo}', umbral={umbral})")


# ========================
# Interfaz simple (sin argparse todavía)
# ========================


def main():
    print("=== Selector de textos ===")

    entrada = input("Ruta de archivo o carpeta: ").strip().strip('"')
    ruta = Path(entrada)

    if not ruta.exists():
        print("Ruta no válida.")
        return

    modo = input("Modo: 1=palabras, 2=parrafos: ").strip() or "1"

    if modo == "2":
        n_txt = input("Cuantos parrafos mostrar por lista (default 5): ").strip()
        n = int(n_txt) if n_txt else 5

        nivel = input("Nivel editorial (lector/editor/académico) [lector]:").strip().lower() or "lector"
        nivel = nivel.replace("á","a").replace("é","e").replace("í","i").replace("ó","o").replace("ú","u")

        if nivel not in PERFILES:
            print("Nivel no reconocido, usando 'lector'")
            nivel = "lector"

        texto = leer_texto(ruta)
        densos, repetitivos, perfil = seleccionar_parrafos(texto, STOPWORDS_ES, n=10, modo=nivel)
        rango = f"{perfil.score_min}–{perfil.score_max}" if perfil.score_max is not None else f">= {perfil.score_min}"
        print("Modo:", perfil.nombre, "| Umbral:", rango)

        print("TOTAL DENSOS:", len(densos))
        print("TOTAL REPETITIVOS:", len(repetitivos))

        imprimir_seleccion("PARRAFOS MAS DENSOS (posibles buenos)", densos)
        imprimir_seleccion("PARRAFOS MAS REPETITIVOS (posible humo)", repetitivos)

        resp = input("\n¿Guardar reporte? (s/n): ").strip().lower()

        if resp in ("s", "si", "sí", "y", "yes"):
            salida_txt = input("Nombre del reporte (default: reporte.txt): ").strip()
            if not salida_txt:
                salida_txt = "reporte.txt"

            ruta_salida = ruta.parent / salida_txt

            contenido = ""
            contenido += "=== Selector de textos ===\n"
            contenido += f"Archivo: {ruta}\n"
            contenido += f"Modo: parrafos | n={n}\n\n"

            def volcar(titulo, items):
                nonlocal contenido
                contenido += f"\n=== {titulo} ===\n"
                for idx, p, m in items:
                    top_str = ", ".join([f"{w}({c})" for w, c in m.get("top", [])]) if m.get("top") else "-"
                    contenido += f"\nP{idx} | palabras:{m.get('palabras')} | densidad:{m.get('densidad')} | diversidad:{m.get('diversidad')}\n"
                    contenido += f"Top: {top_str}\n"
                    contenido += f"score:{m.get('score', 0):.3f}\n"
                    contenido += f"Vista: {preview(p)}\n"

            volcar("PARRAFOS MAS DENSOS (posibles buenos)", densos)
            volcar("PARRAFOS MAS REPETITIVOS (posible humo)", repetitivos)

            guardar_reporte(ruta_salida, contenido)
            print(f"\n✅ Reporte guardado en: {ruta_salida}")
        else:
            print("Ok, no se guardó reporte.")

        return


if __name__ == "__main__":
    main()

    