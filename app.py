import streamlit as st
from datetime import date
from decimal import Decimal 
from sqlalchemy import create_engine, Column, Integer, String, Date, Numeric
from sqlalchemy.orm import declarative_base, sessionmaker

DB_URL = "sqlite:///expenses.db"
engine = create_engine(DB_URL, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()

class Transaction(Base):
    __tablename__ = "transactions"
    id = Column(Integer, primary_key=True)
    txn_date = Column(Date, nullable=False)
    amount = Column(Numeric(10, 2), nullable=False)
    merchant = Column(String, nullable=False)
    category = Column(String, nullable=False)
    note = Column(String, nullable=True)

Base.metadata.create_all(engine)

st.set_page_config(page_title="Smart Expense Manager", layout="wide")
st.title("Smart Expense Manager")

with st.sidebar:
    st.header("Ajouter une dépense")
    txn_date = st.date_input("Date", value=date.today())
    merchant = st.text_input("Libellé / Marchand", placeholder="IGA, STM, Uber, Amazon...")
    amount = st.number_input("Montant ($)", min_value=0.0, step=1.0, format="%.2f")
    category = st.text_input("Catégorie (optionnel)", placeholder="Courses, Transport...")
    note = st.text_area("Note (optionnel)", height=80)

    if st.button("Enregistrer", use_container_width=True):
        if not merchant.strip():
            st.error("Le libellé est obligatoire.")
        elif amount <= 0:
            st.error("Le montant doit être > 0")
        else:
            with SessionLocal() as db:
                t = Transaction(txn_date=txn_date, amount=Decimal(str(amount)), merchant=merchant.strip(), category=category.strip() or None, note=note.strip() or None,)
                db.add(t)
                db.commit()
            st.success("Dépense enregistrée.")

st.subheader("Historique")

with SessionLocal() as db:
    rows = db.query(Transaction).order_by(Transaction.txn_date.desc(), Transaction.id.desc()).all()

if not rows:
    st.info("Aucune dépense pour l'instant. Ajoute-en une via la barre latérale.")
else:
    data = [
        {
            "Date": r.txn_date.isoformat(),
            "Marchand": r.merchant,
            "Montant": float(r.amount),
            "Catégorie": r.category or "",
            "Note": r.note or "",
        }
        for r in rows
    ]
    st.dataframe(data, use_container_width=True)