from django.db import transaction
from .models import CarMake, CarModel


@transaction.atomic
def initiate():
    data = [
        ("NISSAN", "Great cars. Japanese technology", [
            ("Pathfinder", "SUV", 1),
            ("Qashqai", "SUV", 2),
            ("XTRAIL", "SUV", 3),
        ]),
        ("Mercedes", "Great cars. German technology", [
            ("A-Class", "SUV", 4),
            ("C-Class", "SUV", 5),
            ("E-Class", "SUV", 6),
        ]),
        ("Audi", "Great cars. German technology", [
            ("A4", "SUV", 7),
            ("A5", "SUV", 8),
            ("A6", "SUV", 9),
        ]),
        ("Kia", "Great cars. Korean technology", [
            ("Sorrento", "SUV", 10),
            ("Carnival", "SUV", 11),
            ("Cerato", "SEDAN", 12),
        ]),
        ("Toyota", "Great cars. Japanese technology", [
            ("Corolla", "SEDAN", 13),
            ("Camry", "SEDAN", 14),
            ("Kluger", "SUV", 15),
        ]),
    ]

    for name, description, car_models in data:
        make, _ = CarMake.objects.get_or_create(
            name=name,
            defaults={"description": description}
        )

        for model_name, car_type, dealer_id in car_models:
            CarModel.objects.get_or_create(
                car_make=make,
                name=model_name,
                defaults={
                    "type": car_type,
                    "year": 2023,
                    "dealer_id": dealer_id
                }
            )
