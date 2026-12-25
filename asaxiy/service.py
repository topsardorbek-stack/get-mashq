# from sqlmodel import Session, select
#
# from .models import Buyurtma, BuyurtmaQatori, Mahsulot, Mijoz
# from .schemas import BuyurtmaSorovi
#
# def buyurtma_ber(engine, sorov: BuyurtmaSorovi) -> Buyurtma:
#     with Session(engine, expire_on_commit=False) as session:
#         with session.begin():
#             if session.get(Mijoz, sorov.mijoz_id) is None:
#                 raise ValueError("Mijoz topilmadi")
#
#             sonlar = {q.mahsulot_id: q.soni for q in sorov.qatorlar}
#             mahsulotlar: list[Mahsulot] = []
#             for mahsulot_id in sorted(sonlar):
#                 mahsulot = session.exec(
#                     select(Mahsulot).where(Mahsulot.id == mahsulot_id).with_for_update()
#                 ).one_or_none()
#                 if mahsulot is None:
#                     raise ValueError(f"Mahsulot topilmadi: {mahsulot_id}")
#                 if mahsulot.ombor_qoldigi < sonlar[mahsulot_id]:
#                     raise ValueError(f"Omborda yetarli emas: {mahsulot.nomi}")
#                 mahsulotlar.append(mahsulot)
#
#             buyurtma = Buyurtma(mijoz_id=sorov.mijoz_id, umumiy_summa=0, holati="yangi")
#             session.add(buyurtma)
#             session.flush()
#             assert buyurtma.id is not None
#             for mahsulot in mahsulotlar:
#                 assert mahsulot.id is not None
#                 soni = sonlar[mahsulot.id]
#                 mahsulot.ombor_qoldigi -= soni
#                 buyurtma.umumiy_summa += mahsulot.narxi * soni
#                 session.add(
#                     BuyurtmaQatori(
#                         buyurtma_id=buyurtma.id,
#                         mahsulot_id=mahsulot.id,
#                         soni=soni,
#                         narxi=mahsulot.narxi,
#                     )
#                 )
#             session.flush()
#         return buyurtma


from sqlmodel import Session, select

from .models import Buyurtma, BuyurtmaQatori, Mahsulot, Mijoz
from .schemas import BuyurtmaSorovi


def buyurtma_ber(engine, sorov: BuyurtmaSorovi) -> Buyurtma:
    with Session(engine, expire_on_commit=False) as session:
        with session.begin():

            # 1. Mijozni tekshirish
            mijoz = session.get(Mijoz, sorov.mijoz_id)

            if mijoz is None:
                raise ValueError("Mijoz topilmadi")

            # 2. Yetkazib berish manzilini olish
            manzil = (
                getattr(sorov, "yetkazish_manzili", None)
                or mijoz.manzil
                or ""
            ).strip()

            if not manzil:
                raise ValueError("Yetkazish manzilini kiriting")

            # 3. To‘lov usulini aniqlash
            tolov = getattr(sorov, "tolov_usuli", None) or "naqd"

            # 4. Savatdagi mahsulotlar sonini hisoblash
            sonlar: dict[int, int] = {}

            for q in sorov.qatorlar:
                if q.soni <= 0:
                    raise ValueError(
                        "Mahsulot soni musbat bo‘lishi kerak"
                    )

                sonlar[q.mahsulot_id] = (
                    sonlar.get(q.mahsulot_id, 0) + q.soni
                )

            if not sonlar:
                raise ValueError("Savat bo‘sh")

            # 5. Ombordagi mahsulotlarni tekshirish
            mahsulotlar: list[Mahsulot] = []

            for mahsulot_id in sorted(sonlar):
                mahsulot = session.exec(
                    select(Mahsulot)
                    .where(Mahsulot.id == mahsulot_id)
                    .with_for_update()
                ).one_or_none()

                if mahsulot is None:
                    raise ValueError(
                        f"Mahsulot topilmadi: {mahsulot_id}"
                    )

                if mahsulot.ombor_qoldigi < sonlar[mahsulot_id]:
                    raise ValueError(
                        f"Omborda yetarli emas: {mahsulot.nomi}"
                    )

                mahsulotlar.append(mahsulot)

            # 6. Buyurtma yaratish
            buyurtma = Buyurtma(
                mijoz_id=sorov.mijoz_id,
                umumiy_summa=0,
                holati="yangi",
                yetkazish_manzili=manzil,
                tolov_usuli=tolov,
            )

            session.add(buyurtma)
            session.flush()

            assert buyurtma.id is not None

            # 7. Ombor qoldig‘ini kamaytirish
            for mahsulot in mahsulotlar:
                assert mahsulot.id is not None

                soni = sonlar[mahsulot.id]

                mahsulot.ombor_qoldigi -= soni

                # 8. Umumiy summani hisoblash
                buyurtma.umumiy_summa += mahsulot.narxi * soni

                # 9. Buyurtma tarkibini saqlash
                session.add(
                    BuyurtmaQatori(
                        buyurtma_id=buyurtma.id,
                        mahsulot_id=mahsulot.id,
                        soni=soni,
                        narxi=mahsulot.narxi,
                    )
                )

            session.flush()

        return buyurtma