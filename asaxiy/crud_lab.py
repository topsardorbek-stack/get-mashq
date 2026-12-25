from sqlmodel import Session, select
from .models import Kategoriya
from .database import make_engine
from .crud import (
    kategoriya_yaratish, mahsulot_yaratish, mahsulot_olish,
    mahsulot_yangilash, mahsulot_ochirish, mahsulotlar_royxati,
)
from .schemas import KategoriyaKirish, MahsulotKirish, MahsulotYangilash

engine = make_engine()

with Session(engine) as session:
    kategoriya = session.exec(
        select(Kategoriya).where(
            Kategoriya.nomi == "Yozuv anjomlari"
        )
    ).first()

    if kategoriya is None:
        kategoriya = kategoriya_yaratish(
            session,
            KategoriyaKirish(nomi="Yozuv anjomlari")
        )

    mahsulot = mahsulot_yaratish(
        session,
        MahsulotKirish(
            kategoriya_id=kategoriya.id,
            nomi="Ko‘k sharikli ruchka",
            narxi=18000,
            ombor_qoldigi=10,
        )
    )

    print("CREATE:", mahsulot.id, mahsulot.narxi)
    print("READ:", mahsulot_olish(session, mahsulot.id).nomi)
    print("LIST:", len(mahsulotlar_royxati(session, kategoriya.id)))

    yangisi = mahsulot_yangilash(
        session,
        mahsulot.id,
        MahsulotYangilash(narxi=20000)
    )

    print("UPDATE:", yangisi.narxi)

    mahsulot_ochirish(session, mahsulot.id)

    print("DELETE:", len(mahsulotlar_royxati(session, kategoriya.id)))

engine.dispose()