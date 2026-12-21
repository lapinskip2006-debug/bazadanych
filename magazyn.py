import random
import pandas as pd

DOMYSLNE_TOWARY: list[str] = [
    "Paleta EUR 1200x800",
    "Folia stretch czarna",
    "Karton klapowy B3",
    "Taśma pakowa akrylowa",
    "Silnik elektryczny 2.2 kW",
    "Łożysko kulkowe 6205",
    "Czujnik indukcyjny M12",
]


def generuj_towary(seed: int = 42) -> pd.DataFrame:
    """Tworzy powtarzalny DataFrame z początkowym stanem magazynowym."""
    rng = random.Random(seed)
    wiersze = [
        {"nazwa": nazwa, "liczba": rng.randint(0, 40)}
        for nazwa in DOMYSLNE_TOWARY
    ]
    df = pd.DataFrame(wiersze, columns=["nazwa", "liczba"])
    df["nazwa"] = df["nazwa"].astype(str)
    df["liczba"] = df["liczba"].astype(int)
    return df


def przyjecie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """Zwiększa stan istniejącego towaru lub dopisuje nowy towar do kopii DataFrame."""
    if n <= 0:
        raise ValueError("Ilość przyjęcia musi być większa od zera.")

    nazwa_czyszczona = nazwa.strip()
    if not nazwa_czyszczona:
        raise ValueError("Nazwa towaru nie może być pusta.")

    wynik = df.copy()
    maska = wynik["nazwa"] == nazwa_czyszczona

    if maska.any():
        # Bezpieczna aktualizacja po masce i nazwie kolumny (bez przypisań łańcuchowych)
        wynik.loc[maska, "liczba"] = wynik.loc[maska, "liczba"] + int(n)
        return wynik

    nowy_wiersz = pd.DataFrame(
        [{"nazwa": nazwa_czyszczona, "liczba": int(n)}],
        columns=["nazwa", "liczba"],
    )
    wynik = pd.concat([wynik, nowy_wiersz], ignore_index=True)
    return wynik


def wydanie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """Zmniejsza stan towaru na kopii DataFrame; zgłasza ValueError przy braku lub niedoborze."""
    if n <= 0:
        raise ValueError("Ilość wydania musi być większa od zera.")

    nazwa_czyszczona = nazwa.strip()
    wynik = df.copy()
    maska = wynik["nazwa"] == nazwa_czyszczona

    if not maska.any():
        raise ValueError(f"Towar '{nazwa_czyszczona}' nie istnieje w magazynie.")

    # Pobieramy aktualny stan pierwszego dopasowanego wiersza
    biezacy_stan = int(wynik.loc[maska, "liczba"].iloc[0])
    ilosc = int(n)

    if biezacy_stan < ilosc:
        raise ValueError(
            f"Za mało towaru '{nazwa_czyszczona}': dostępnych {biezacy_stan} szt., żądano {ilosc} szt."
        )

    # Stan może spaść do 0, ale wiersz pozostaje w tabeli
    wynik.loc[maska, "liczba"] = biezacy_stan - ilosc
    return wynik


def podsumowanie_stanu(df: pd.DataFrame) -> dict[str, int]:
    """Zwraca podstawowe statystyki stanu magazynowego."""
    if df.empty:
        return {"liczba_pozycji": 0, "lacznie_sztuk": 0, "pozycje_zero": 0}

    return {
        "liczba_pozycji": int(len(df)),
        "lacznie_sztuk": int(df["liczba"].sum()),
        "pozycje_zero": int((df["liczba"] == 0).sum()),
    }
