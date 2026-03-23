"""
Скрипт для заполнения бд тестовыми данными.
Запуск: python seed.py
"""

from app.database import SessionLocal, engine
from app.models import Base, Building, Activity, Organization, Phone

Base.metadata.create_all(bind=engine)

db = SessionLocal()

# -- Buildings ----------------------------------------------------
b1 = Building(
    address="г. Москва, ул. Ленина 1, офис 3", latitude=55.7558, longitude=37.6173
)
b2 = Building(address="г. Москва, Блюхера 32/1", latitude=55.7600, longitude=37.6300)
b3 = Building(address="г. Москва, ул. Садовая 15", latitude=55.7500, longitude=37.6050)
b4 = Building(
    address="г. Новосибирск, Красный проспект 10", latitude=54.9884, longitude=82.9140
)
db.add_all([b1, b2, b3, b4])
db.flush()

# -- Activities (tree, max 3 levels) -----------------------------
food = Activity(name="Еда")
meat = Activity(name="Мясная продукция", parent=food)
dairy = Activity(name="Молочная продукция", parent=food)
beef = Activity(name="Говядина", parent=meat)  # 3rd level

cars = Activity(name="Автомобили")
trucks = Activity(name="Грузовые", parent=cars)
sedans = Activity(name="Легковые", parent=cars)
parts = Activity(name="Запчасти", parent=cars)
accessories = Activity(name="Аксессуары", parent=cars)

db.add_all([food, meat, dairy, beef, cars, trucks, sedans, parts, accessories])
db.flush()

# -- Organizations ------------------------------------------------
org1 = Organization(name='ООО "Рога и Копыта"', building=b1)
org1.phones = [Phone(number="2-222-222"), Phone(number="8-923-666-13-13")]
org1.activities = [meat, dairy]

org2 = Organization(name='ИП "Молочный Мир"', building=b1)
org2.phones = [Phone(number="3-333-333")]
org2.activities = [dairy]

org3 = Organization(name='ООО "АвтоМаг"', building=b2)
org3.phones = [Phone(number="8-800-100-20-30")]
org3.activities = [sedans, parts]

org4 = Organization(name='ЗАО "Грузоперевозки Сибири"', building=b4)
org4.phones = [Phone(number="8-383-200-10-10")]
org4.activities = [trucks]

org5 = Organization(name='ИП "Мясной Двор"', building=b3)
org5.phones = [Phone(number="8-495-123-45-67")]
org5.activities = [beef]

org6 = Organization(name='ООО "АвтоЗапчасти Плюс"', building=b2)
org6.phones = [Phone(number="8-800-555-00-11")]
org6.activities = [parts, accessories]

db.add_all([org1, org2, org3, org4, org5, org6])
db.commit()
db.close()

print("✅ Seed completed successfully!")
print("   Buildings:     4")
print("   Activities:    9  (3 levels max)")
print("   Organizations: 6")
