streamlit
pandas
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
    import streamlit as st
from magazyn import generuj_towary, przyjecie, wydanie, filtruj_niski_stan

st.set_page_config(page_title="Magazyn – etap 1", layout="centered")
st.title("Magazyn części zamiennych i BHP")
st.caption("Dane przechowywane wyłącznie w pamięci sesji (bez pliku i bazy danych).")

# Inicjalizacja danych dokładnie raz na sesję użytkownika
if "towary" not in st.session_state:
    st.session_state["towary"] = generuj_towary(seed=42)

# Formularz operacji magazynowych
with st.form("formularz_operacji", clear_on_submit=False):
    st.subheader("Nowa operacja")
    nazwa = st.text_input("Towar", placeholder="np. Rękawice robocze")
    ilosc = st.number_input("Ilość", min_value=1, step=1, value=1)
    operacja = st.radio("Rodzaj operacji", ["Przyjęcie", "Wydanie"], horizontal=True)
    zatwierdz = st.form_submit_button("Wykonaj operację")

if zatwierdz:
    try:
        if operacja == "Przyjęcie":
            st.session_state["towary"] = przyjecie(
                st.session_state["towary"], nazwa, int(ilosc)
            )
            st.success(f"Przyjęto {int(ilosc)} szt. towaru: {nazwa.strip()}.")
        else:
            st.session_state["towary"] = wydanie(
                st.session_state["towary"], nazwa, int(ilosc)
            )
            st.success(f"Wydano {int(ilosc)} szt. towaru: {nazwa.strip()}.")
    except ValueError as blad:
        st.error(str(blad))

# Wyświetlenie aktualnego stanu magazynu
st.subheader("Aktualny stan magazynu")
df_aktualne = st.session_state["towary"]
st.dataframe(df_aktualne, use_container_width=True, hide_index=True)

# Dodatkowa funkcja: podgląd niskich stanów
st.subheader("Alert niskiego stanu")
prog = st.number_input("Pokaż towary ze stanem mniejszym lub równym:", min_value=0, step=1, value=10)
df_niskie = filtruj_niski_stan(df_aktualne, int(prog))

if df_niskie.empty:
    st.info("Brak towarów poniżej zadanego progu.")
else:
    st.dataframe(df_niskie, use_container_width=True, hide_index=True)
