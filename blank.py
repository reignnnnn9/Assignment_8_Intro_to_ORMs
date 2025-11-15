from sqlalchemy import create_engine, Integer, String, ForeignKey, DateTime, Text, Table, Column
from sqlalchemy.orm import declarative_base, relationship, sessionmaker, Mapped, mapped_column
from datetime import datetime

engine = create_engine('sqlite:///clinic.db')
Base = declarative_base()

Session = sessionmaker(bind=engine)
session = Session()


class Appointment(Base):
    __tablename__ = 'appointments'

    id: Mapped[int] = mapped_column(primary_key=True)
    pet_id: Mapped[int] = mapped_column(ForeignKey('pets.id'), nullable=False)
    veterinarian_id: Mapped[int] = mapped_column(ForeignKey('veterinarians.id'), nullable=False)
    appointment_date: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    notes: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(20), default='Scheduled')

    pet: Mapped['Pet'] = relationship('Pet', back_populates='appointments')
    veterinarian: Mapped['Veterinarian'] = relationship('Veterinarian', back_populates='appointments')

class Owner(Base):
    __tablename__ = 'owners'

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    phone: Mapped[str] = mapped_column(String(20), nullable=False)
    email: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)

    pets: Mapped[list['Pet']] = relationship('Pet', back_populates='owner', cascade='all, delete-orphan')

class Pet(Base):
    __tablename__ = 'pets'

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    species: Mapped[str] = mapped_column(String(20), nullable=False)
    breed: Mapped[str] = mapped_column(String(50))
    age: Mapped[int] = mapped_column(Integer)
    owner_id: Mapped[int] = mapped_column(ForeignKey('owners.id'), nullable=False)

    owner: Mapped['Owner'] = relationship('Owner', back_populates='pets')
    appointments: Mapped[list['Appointment']] = relationship('Appointment', back_populates='pet')
    veterinarians: Mapped[list['Veterinarian']] = relationship('Veterinarian', secondary='appointments', viewonly=True)

class Veterinarian(Base):
    __tablename__ = 'veterinarians'

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    specialization: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)

    appointments: Mapped[list['Appointment']] = relationship('Appointment', back_populates='veterinarian')
    pets: Mapped[list['Pet']] = relationship('Pet', secondary='appointments', viewonly=True)

# Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)

owner1 = Owner(name="Brian", phone="123-456-7890", email="b@email.com")
owner2 = Owner(name="Nat", phone="098-765-4321", email="n@email.com")
owner3 = Owner(name="Bee", phone="777-999-9852", email="bee@email.com")
session.add_all([owner1, owner2, owner3])
session.commit()

pets = [
    Pet(name="Skai", species="Cat", breed="DSH", age=2, owner=owner1),
    Pet(name="Haru", species="Cat", breed="DSH", age=1, owner=owner2),
    Pet(name="Morgana", species="Lizard", breed="N/A", age=3, owner=owner3),
    Pet(name="Isis", species="Dog", breed="Mix", age=10, owner=owner3),
    Pet(name="Ren", species="Cat", breed="DSH", age=2, owner=owner3),
    Pet(name="Polly", species="Bird", breed="Parrot", age=2, owner=owner3)
]
session.add_all(pets)
session.commit()

vet1 = Veterinarian(name="Dr. Kim", specialization="General", email="kim@example.com")
vet2 = Veterinarian(name="Dr. Lee", specialization="Nutritionist", email="lee@example.com")
session.add_all([vet1, vet2])
session.commit()

appointments = [
    Appointment(pet=pets[0], veterinarian=vet1, notes='Regular checkup'),
    Appointment(pet=pets[1], veterinarian=vet1, notes='Vaccination'),
    Appointment(pet=pets[2], veterinarian=vet2, notes='Soft Stool'),
    Appointment(pet=pets[3], veterinarian=vet1, notes='Regular Checkup'),
    Appointment(pet=pets[4], veterinarian=vet1, notes='Vaccination')
]
session.add_all(appointments)
session.commit()