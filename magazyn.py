import random
import pandas as pd


def generuj_towary(seed: int = 42) -> pd.DataFrame:
    """
    Generuje początkowy stan magazynu (wariant: części zamienne i BHP).
    Używa lokalnego generatora random.Random(seed), aby dane były powtarzalne.
    """
    rng = random.Random(seed)
    nazwy = [
        "Rękawice robocze",
        "Kask ochronny biały",
        "Okulary przeciwodpryskowe",
        "Taśma pakowa 48mm",
        "Folia stretch czarna",
        "Złączka pneumatyczna 8mm",
        "Filtr powietrza F-12",
    ]

    dane = [
        {"nazwa": nazwa, "liczba": rng.randint(5, 40)}
        for nazwa in nazwy
    ]

    df = pd.DataFrame(dane)
    df["nazwa"] = df["nazwa"].astype("string")
    df["liczba"] = df["liczba"].astype("int64")
    return df


def przyjecie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """
    Dodaje n sztuk towaru do magazynu.
    Jeśli towaru nie ma w tabeli, dopisuje nowy wiersz przez pd.concat.
    """
    nazwa_czysta = nazwa.strip()
    if not nazwa_czysta:
        raise ValueError("Nazwa towaru nie może być pusta.")
    if n < 1:
        raise ValueError("Ilość przyjęcia musi być większa lub równa 1.")

    nowy_df = df.copy()
    maska = nowy_df["nazwa"].str.lower() == nazwa_czysta.lower()

    if maska.any():
        nowy_df.loc[maska, "liczba"] = nowy_df.loc[maska, "liczba"] + int(n)
    else:
        nowy_wiersz = pd.DataFrame(
            [{"nazwa": nazwa_czysta, "liczba": int(n)}]
        )
        nowy_wiersz["nazwa"] = nowy_wiersz["nazwa"].astype("string")
        nowy_wiersz["liczba"] = nowy_wiersz["liczba"].astype("int64")
        nowy_df = pd.concat([nowy_df, nowy_wiersz], ignore_index=True)

    return nowy_df


def wydanie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """
    Odejmuje n sztuk towaru z magazynu.
    Zgłasza ValueError, jeśli towaru nie ma lub stan byłby ujemny.
    Przy stanie 0 wiersz pozostaje w tabeli.
    """
    nazwa_czysta = nazwa.strip()
    if not nazwa_czysta:
        raise ValueError("Nazwa towaru nie może być pusta.")
    if n < 1:
        raise ValueError("Ilość wydania musi być większa lub równa 1.")

    nowy_df = df.copy()
    maska = nowy_df["nazwa"].str.lower() == nazwa_czysta.lower()

    if not maska.any():
        raise ValueError(f"Brak towaru '{nazwa_czysta}' w magazynie.")

    aktualny_stan = int(nowy_df.loc[maska, "liczba"].iloc[0])
    if aktualny_stan < n:
        raise ValueError(
            f"Za mało towaru '{nazwa_czysta}'. Dostępne: {aktualny_stan} szt., próba wydania: {n} szt."
        )

    nowy_df.loc[maska, "liczba"] = aktualny_stan - int(n)
    return nowy_df


def filtruj_niski_stan(df: pd.DataFrame, prog: int) -> pd.DataFrame:
    """
    Dodatkowa funkcja: zwraca towary, których stan jest mniejszy lub równy podanemu progowi.
    """
    return df.loc[df["liczba"] <= int(prog)].copy().reset_index(drop=True)
