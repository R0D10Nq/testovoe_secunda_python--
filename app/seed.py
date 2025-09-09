"""Простой сидер: заполняем базу тестовыми данными, если она пустая."""
from __future__ import annotations

from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.models import Activity, Building, Organization, OrganizationPhone


def seed() -> None:
    """Создаёт базовые записи: здания, дерево деятельностей и пару организаций с телефонами.
    Запускается безопасно: если данные уже есть, просто выходим.
    """
    db: Session = SessionLocal()
    try:
        # Если данные уже есть, не трогаем
        has_orgs = db.query(Organization).first() is not None
        if has_orgs:
            print("Сид: данные уже есть, пропускаем")
            return

        # Здания
        b1 = Building(address="г. Москва, ул. Ленина 1, офис 3", latitude=55.7522, longitude=37.6156)
        b2 = Building(address="г. Москва, ул. Тверская 7", latitude=55.7652, longitude=37.6040)
        b3 = Building(address="г. Москва, ул. Арбат 12", latitude=55.7520, longitude=37.5926)
        b4 = Building(address="г. Москва, ул. Блюхера 32/1", latitude=55.7900, longitude=37.7000)
        db.add_all([b1, b2, b3, b4])

        # Дерево деятельностей (глубина <= 3)
        a_food = Activity(name="Еда", level=1)
        a_meat = Activity(name="Мясная продукция", parent=a_food, level=2)
        a_milk = Activity(name="Молочная продукция", parent=a_food, level=2)

        a_auto = Activity(name="Автомобили", level=1)
        a_trucks = Activity(name="Грузовые", parent=a_auto, level=2)
        a_cars = Activity(name="Легковые", parent=a_auto, level=2)
        a_parts = Activity(name="Запчасти", parent=a_auto, level=2)
        a_access = Activity(name="Аксессуары", parent=a_parts, level=3)

        db.add_all([a_food, a_meat, a_milk, a_auto, a_trucks, a_cars, a_parts, a_access])
        db.flush()

        # Организации
        o1 = Organization(name="ООО Рога и Копыта", building=b1, activities=[a_meat, a_food])
        o2 = Organization(name="ИП Мясокомбинат", building=b2, activities=[a_meat])
        o3 = Organization(name="ООО МолокоПром", building=b3, activities=[a_milk])
        o4 = Organization(name="ООО АвтоТрейд", building=b3, activities=[a_cars, a_auto])
        o5 = Organization(name="ООО ДетальМаркет", building=b4, activities=[a_parts, a_access])

        db.add_all([o1, o2, o3, o4, o5])
        db.flush()

        # Телефоны
        db.add_all([
            OrganizationPhone(organization=o1, phone="2-222-222"),
            OrganizationPhone(organization=o1, phone="8-923-666-13-13"),
            OrganizationPhone(organization=o2, phone="3-333-333"),
            OrganizationPhone(organization=o3, phone="8-900-111-22-33"),
            OrganizationPhone(organization=o4, phone="8-800-555-35-35"),
            OrganizationPhone(organization=o5, phone="8-495-123-45-67"),
        ])

        db.commit()
        print("Сид: готово")
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed()
