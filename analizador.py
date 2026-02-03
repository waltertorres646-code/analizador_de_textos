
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
import re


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



# ========================
# Interfaz simple (sin argparse todavía)
# ========================


def main() -> None:
    print("=== Analizador de textos ===")
    entrada = input("Ruta de archivo o carpeta: ").strip().strip('"')
    top_n_txt = input("Top N palabras (por defecto 10): ").strip()
    top_n = int(top_n_txt) if top_n_txt else 10

    ruta = Path(entrada)

    if not ruta.exists():
        print("Esa ruta no existe. Revisa y vuelve a intentar.")
        return
    
    if ruta.is_file():
        res = analizar_archivo(ruta, top_n=top_n)
        reporte = formatear_resultado(res)
        print("\n" + reporte)

        if input("¿Guardar reporte? (s/n): ").strip().lower() == "s":
            salida = input("Ruta de salida (ej: reports/reporte.txt): ").strip().strip('"')
            guardar_reporte(Path(salida), reporte)
            print("Reporte guardado.")
        return
    
    # Si es carpeta:
    resultados = analizar_carpeta(ruta, top_n=top_n)
    reporte_partes = [resumen_global(resultados),"\n"]

    for r in resultados:
        reporte_partes.append(formatear_resultado(r))
        reporte_partes.append("\n")

    reporte_final = "".join(reporte_partes)
    print("\n" + reporte_final)

    if input("¿Guardar reporte global? (s/n): ").strip().lower() == "s":
        salida = input("Ruta de salida (ej: reports/reporte_global.txt): ").strip().strip('"')
        guardar_reporte(Path(salida), reporte_final)


if __name__ == "__main__":
    main()

    