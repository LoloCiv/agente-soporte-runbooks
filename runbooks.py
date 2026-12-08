from pathlib import Path

CARPETA_RUNBOOKS = Path(__file__).parent / "data" / "runbooks"


def cargar_runbooks(carpeta: Path | str = CARPETA_RUNBOOKS) -> dict[str, str]:
  
    carpeta = Path(carpeta)
    runbooks = {
        archivo.stem: archivo.read_text(encoding="utf-8")
        for archivo in sorted(carpeta.glob("*.md"))
    }
    if not runbooks:
        raise RuntimeError(f"No se encontraron runbooks (.md) en {carpeta}")
    return runbooks


if __name__ == "__main__":
    for id_runbook, texto in cargar_runbooks().items():
        print(f"{id_runbook}: {len(texto)} caracteres")
