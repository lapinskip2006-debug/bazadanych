import streamlit as st
from magazyn import generuj_towary, podsumowanie_stanu, przyjecie, wydanie

st.set_page_config(page_title="Magazyn – Etap 1", layout="centered")

st.title("System magazynowy (Etap 1 – pamięć RAM)")
st.caption("Dane utrzymywane wyłącznie w bieżącej sesji przeglądarki – bez zapisu na dysk.")

# Inicjalizacja danych tylko raz na sesję użytkownika
if "towary" not in st.session_state:
    st.session_state["towary"] = generuj_towary(seed=42)

df_aktualny = st.session_state["towary"]
istniejace_nazwy = df_aktualny["nazwa"].tolist()

with st.form("formularz_ruchu", clear_on_submit=False):
    wybor_trybu = st.radio(
        "Wybierz opcję z listy",
        options=["Istniejący towar", "Nowy towar"],
        horizontal=True,
    )

    if wybor_trybu == "Istniejący towar" and istniejace_nazwy:
        nazwa_towaru = st.selectbox("Towar", options=istniejace_nazwy)
    else:
        nazwa_towaru = st.text_input("Towar", placeholder="np. Śruba M8x30")

    ilosc = st.number_input("Ilość", min_value=1, step=1, value=1)
    operacja = st.selectbox("Operacja", options=["Przyjęcie", "Wydanie"])

    zatwierdz = st.form_submit_button("Zatwierdź operację")

if zatwierdz:
    try:
        if operacja == "Przyjęcie":
            st.session_state["towary"] = przyjecie(
                st.session_state["towary"], nazwa_towaru, int(ilosc)
            )
            st.success(f"Zarejestrowano przyjęcie: {nazwa_towaru} (+{int(ilosc)} szt.).")
        else:
            st.session_state["towary"] = wydanie(
                st.session_state["towary"], nazwa_towaru, int(ilosc)
            )
            st.success(f"Zarejestrowano wydanie: {nazwa_towaru} (-{int(ilosc)} szt.).")
    except ValueError as err:
        st.error(str(err))

df_po_zmianach = st.session_state["towary"]
statystyki = podsumowanie_stanu(df_po_zmianach)

col1, col2, col3 = st.columns(3)
col1.metric("Liczba pozycji", statystyki["liczba_pozycji"])
col2.metric("Łącznie sztuk", statystyki["lacznie_sztuk"])
col3.metric("Pozycje z 0 szt.", statystyki["pozycje_zero"])

st.subheader("Aktualny stan magazynu")
st.dataframe(df_po_zmianach, use_container_width=True, hide_index=True)

st.subheader("Wykres stanów magazynowych (szt.)")
if not df_po_zmianach.empty:
    # Ustawiamy 'nazwa' jako indeks, aby na osi X pojawiły się nazwy towarów
    df_wykres = df_po_zmianach.set_index("nazwa")[["liczba"]]
    st.bar_chart(df_wykres, use_container_width=True)
else:
    st.info("Brak danych do wyświetlenia na wykresie.")
