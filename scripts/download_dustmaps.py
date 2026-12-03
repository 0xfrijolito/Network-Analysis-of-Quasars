"""Download official Schlegel, Finkbeiner & Davis (1998) dust maps for sfdmap."""

from pathlib import Path
import requests

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_OUTPUT_DIR = PROJECT_ROOT / "data" / "dustmaps"

SFD_URLS = {
    "SFD_dust_4096_ngp.fits": "https://raw.githubusercontent.com/kbarbary/sfddata/master/SFD_dust_4096_ngp.fits",
    "SFD_dust_4096_sgp.fits": "https://raw.githubusercontent.com/kbarbary/sfddata/master/SFD_dust_4096_sgp.fits",
}


def download_real_sfd_maps(output_dir: Path | str = DEFAULT_OUTPUT_DIR) -> None:
    """Download NGP and SGP SFD98 dust maps into `output_dir`."""
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    for filename, url in SFD_URLS.items():
        file_path = output_path / filename

        if file_path.exists():
            # Si el archivo pesa menos de 1 MB, se asume descarga truncada/corrupta.
            if file_path.stat().st_size < 1_000_000:
                print(f"Borrando archivo corrupto/incompleto: {filename}...")
                file_path.unlink()
            else:
                print(f"✓ {filename} ya existe y es válido en {file_path}. Saltando...")
                continue

        print(f"Descargando {filename} desde GitHub (aprox. 45 MB)...")
        try:
            response = requests.get(url, stream=True, timeout=60)
            response.raise_for_status()

            with file_path.open("wb") as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
            print(f"✓ {filename} descargado con éxito en {file_path}.")

        except Exception as exc:
            print(f"Error al descargar {filename}: {exc}")


if __name__ == "__main__":
    print("Iniciando descarga de los mapas SFD desde el repositorio oficial...")
    download_real_sfd_maps()
    print("¡Proceso completado!")
