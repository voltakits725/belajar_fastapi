def buat_profil_mahasiswa(
    nama: str,
    nim: int,
    mata_kuliah: list[str],
    ipk: float | None = None,
) -> dict[str, str | int | float | list[str] | None]:
    return {
        "nama": nama,
        "nim": nim,
        "mata_kuliah": mata_kuliah,
        "ipk": ipk,
    }


# Contoh pemanggilan fungsi untuk uji coba di terminal
if __name__ == "__main__":
    profil = buat_profil_mahasiswa(
        nama="Rafly Kurniawan",
        nim=1124160165,
        mata_kuliah=["Kecerdasan Buatan", "Pemrograman Mobile"],
        ipk=3.85,
    )
    print(profil)