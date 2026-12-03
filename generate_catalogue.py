import csv
from datetime import date, timedelta
from pathlib import Path

products = {
    "Medicines": [
        "Paracetamol", "Cetirizine", "Amoxicillin", "Azithromycin",
        "Ibuprofen", "Diclofenac", "Metformin", "Amlodipine",
        "Atorvastatin", "Omeprazole", "Pantoprazole", "Montelukast",
        "Vitamin C", "Vitamin D3", "Calcium", "Iron Supplement",
        "ORS", "Antacid", "Cough Syrup", "Antiseptic Solution"
    ],
    "First Aid Supplies": [
        "Sterile Gauze", "Cotton Roll", "Adhesive Bandage",
        "Crepe Bandage", "Wound Dressing", "Medical Tape",
        "Burn Dressing", "Elastic Bandage", "Eye Pad",
        "Antiseptic Wipes", "Surgical Cotton", "Plaster Strip",
        "First Aid Kit", "Triangular Bandage", "Wound Cleaning Solution",
        "Disposable Dressing Pack", "Absorbent Gauze",
        "Sterile Swabs", "Medical Adhesive Tape", "Ice Pack"
    ],
    "PPE": [
        "Disposable Gloves", "Nitrile Gloves", "Latex Gloves",
        "Surgical Masks", "N95 Masks", "Face Shield",
        "Disposable Apron", "Protective Gown", "Shoe Covers",
        "Hair Covers", "Safety Goggles", "Isolation Gown",
        "Disposable Cap", "Protective Sleeves", "Respirator Mask",
        "Medical Coverall", "Splash Protection Mask",
        "Disposable PPE Kit", "Protective Glasses", "Biohazard Bag"
    ],
    "Surgical Supplies": [
        "Disposable Syringe", "IV Cannula", "IV Infusion Set",
        "Scalpel Blade", "Surgical Blade", "Suture Material",
        "Surgical Gloves", "Urine Bag", "Catheter",
        "Needle", "Specimen Container", "Suction Tube",
        "Feeding Tube", "Oxygen Mask", "Nebulizer Mask",
        "IV Extension Tube", "Blood Collection Tube",
        "Disposable Surgical Drape", "Surgical Sponge",
        "Sterile Water"
    ],
    "Diagnostic and Pharmacy Products": [
        "Pregnancy Test Kit", "Blood Glucose Test Strips",
        "Blood Lancets", "Urine Test Strips", "Thermometer",
        "Pulse Oximeter", "BP Monitor", "Glucose Meter",
        "Cholesterol Test Kit", "Hemoglobin Test Kit",
        "COVID Antigen Test Kit", "Malaria Test Kit",
        "Dengue Test Kit", "Strep Test Kit",
        "Diagnostic Swab Kit", "Sample Collection Kit",
        "Digital Thermometer", "Nebulizer Kit",
        "First Response Test Kit", "Rapid Diagnostic Kit"
    ]
}

pack_sizes = [
    "Pack of 10", "Pack of 15", "Pack of 20",
    "Pack of 30", "Pack of 50"
]

fields = [
    "name", "category", "batch_number", "quantity",
    "minimum_stock", "price", "expiry_date"
]

Path("data").mkdir(exist_ok=True)

today = date.today()
count = 0

with open("data/product_catalogue.csv", "w", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=fields)
    writer.writeheader()

    for category, names in products.items():
        for product in names:
            for pack_index, pack in enumerate(pack_sizes):
                count += 1

                writer.writerow({
                    "name": f"{product} - {pack}",
                    "category": category,
                    "batch_number": f"MEDSTOCK-DEMO-{count:04d}",
                    "quantity": 50 + (count * 7) % 451,
                    "minimum_stock": 10 + (count % 4) * 5,
                    "price": round(5 + (count * 3.75) % 495, 2),
                    "expiry_date": (
                        today + timedelta(days=180 + (count % 730))
                    ).isoformat()
                })

print(f"Generated {count} unique catalogue entries.")
print("File: data/product_catalogue.csv")
