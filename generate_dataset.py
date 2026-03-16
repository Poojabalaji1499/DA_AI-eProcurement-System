import pandas as pd
import numpy as np
import random
import uuid
import os
import datetime
from faker import Faker

fake = Faker('en_IN')

# Configuration
NUM_TENDERERS = 10500
NUM_TENDERS = 25000
NUM_WORK_ITEMS = 55000
NUM_BIDS = 125000

OUTPUT_DIR = 'data'
os.makedirs(OUTPUT_DIR, exist_ok=True)

print("Starting dataset generation...")

# --- 1. Generate Product Categories ---
categories = [
    "Civil Works", "Electrical Works", "IT Infrastructure", "Software Development",
    "Consultancy Services", "Manpower Supply", "Medical Equipment", "Vehicles",
    "Stationery", "Facility Management", "Security Services", "Catering",
    "Hardware and Tools", "Chemicals", "Pharmaceuticals", "Road Construction",
    "Water Supply", "Waste Management", "Agriculture Products", "Textiles"
]
df_categories = pd.DataFrame({
    'category_id': [f"CAT_{i:03d}" for i in range(1, len(categories) + 1)],
    'category_name': categories
})

# --- 2. Generate Tenderers ---
print("Generating Tenderers...")
def generate_pan():
    return "".join(random.choices("ABCDEFGHIJKLMNOPQRSTUVWXYZ", k=5)) + \
           "".join(random.choices("0123456789", k=4)) + \
           random.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ")

tenderer_data = []
for i in range(NUM_TENDERERS):
    pan = generate_pan()
    
    # Intentional noise in PAN
    if random.random() < 0.05:
        # Invalid PAN format
        pan = pan[:8] # too short
    elif random.random() < 0.02:
        pan = "" # Missing PAN
        
    pincode = fake.postcode()
    # Intentional noise in Pincode
    if random.random() < 0.05:
        pincode = "".join(random.choices("0123456789", k=5)) # 5 digits instead of 6
    elif random.random() < 0.02:
        pincode = "N/A"
        
    tenderer_data.append({
        'tenderer_id': f"VEN_{100000+i}",
        'name': fake.company() if random.random() > 0.02 else "", # Missing name noise
        'PAN': pan,
        'address': fake.address().replace('\n', ', '),
        'pincode': pincode
    })

df_tenderers = pd.DataFrame(tenderer_data)

# Inject Duplicates in Tenderers
duplicates = df_tenderers.sample(frac=0.03) 
df_tenderers = pd.concat([df_tenderers, duplicates], ignore_index=True)


# --- 3. Generate Basic Tender Details ---
print("Generating Basic Tenders...")
orgs = ["Ministry of Defense", "NHAI", "Indian Railways", "PWD Maharashtra", 
        "CPWD", "ONGC", "NTPC", "BSNL", "DGCA", "Department of Post"]
statuses = ["Published", "Expired", "Cancelled", "Retender", "Open", "Awarded"]

tender_data = []
for i in range(NUM_TENDERS):
    start_date = fake.date_time_between(start_date='-2y', end_date='now')
    # Sometime formatting is irregular
    date_str = start_date.strftime("%Y-%m-%d %H:%M:%S")
    if random.random() < 0.05:
        date_str = start_date.strftime("%d/%m/%Y") # mixed formatting
        
    tender_data.append({
        'tender_id': f"TND_{202400000+i}",
        'tender_reference': f"REF/{random.randint(1000,9999)}/{random.choice('ABCDEF')}",
        'org_chain': random.choice(orgs) + " | " + fake.city(),
        'created_date': date_str,
        'tender_status': random.choices(statuses, weights=[0.4, 0.1, 0.05, 0.05, 0.2, 0.2])[0]
    })

df_tenders = pd.DataFrame(tender_data)


# --- 4. Generate Work Items ---
print("Generating Work Items...")
work_item_data = []
tender_ids = df_tenders['tender_id'].tolist()
cat_ids = df_categories['category_id'].tolist()

for i in range(NUM_WORK_ITEMS):
    t_id = random.choice(tender_ids)
    
    val = round(np.random.lognormal(mean=14, sigma=1.5), 2)
    # inject nan
    if random.random() < 0.03:
         val = np.nan
            
    desc = fake.catch_phrase()
    if random.random() < 0.1:
        desc = "" # Missing description
    elif random.random() < 0.05:
        desc = desc.upper() # Mixed case
        
    location = fake.city()
    if random.random() < 0.05:
        # Invalid location noise
        location = "Loc_" + str(random.randint(1,999))
        
    pcode = fake.postcode()
    if random.random() < 0.04:
        pcode = "XYZ" # Invalid
        
    work_item_data.append({
        'work_item_id': f"WI_{3000000+i}",
        'tender_id': t_id,
        'tender_title': f"{random.choice(['Supply of', 'Construction of', 'Maintenance for', 'Procurement of'])} {fake.word().capitalize()}",
        'work_description': desc,
        'tender_value': val,
        'tender_validity': random.choice([30, 60, 90, 120, 180, 365, "90 Days", "One Year"]), # mixed formatting
        'pincode': pcode,
        'created_date': fake.date_between(start_date='-2y', end_date='now').strftime("%Y-%m-%d"),
        'org_code': f"ORG_{random.randint(10, 99)}",
        'product_category': random.choice(cat_ids),
        'location': location,
        'inviting_officer': fake.name()
    })

df_work_items = pd.DataFrame(work_item_data)
# Add some duplicates
df_work_items = pd.concat([df_work_items, df_work_items.sample(frac=0.01)], ignore_index=True)


# --- 5. Generate Bids ---
print("Generating Bids...")
bid_data = []
wi_ids = df_work_items['work_item_id'].tolist()
vendor_ids = df_tenderers['tenderer_id'].tolist()

bid_statuses = ["Accepted", "Rejected", "Pending", "Withdrawn"]

# To assign ranks we should group them, but we can fake it
# Just generate random bids
for i in range(NUM_BIDS):
    w_id = random.choice(wi_ids)
    v_id = random.choice(vendor_ids)
    
    # Try to find corresponding tender value to make the bid realistic
    # (Since this is slow to search, we just generate a random value in a reasonable range)
    # We'll just generate lognormal
    bid_val = round(np.random.lognormal(mean=14, sigma=1.5), 2)
    if random.random() < 0.02:
        bid_val = np.nan
        
    b_date = fake.date_time_between(start_date='-1y', end_date='now').strftime("%Y-%m-%d %H:%M:%S")
    if random.random() < 0.05:
        b_date = np.nan # Missing date
        
    bid_data.append({
        'bid_id': f"BID_{40000000+i}",
        'work_item_id': w_id,
        'bidder_id': v_id,
        'bid_value': bid_val,
        'bid_rank': random.choice(["L1", "L2", "L3", "L4", "L5", "Unranked"]),
        'bid_status': random.choice(bid_statuses),
        'bid_date': b_date
    })

df_bids = pd.DataFrame(bid_data)
# Inject duplicates
df_bids = pd.concat([df_bids, df_bids.sample(frac=0.02)], ignore_index=True)


# --- 6. Save Data and Summary ---
print("Saving datasets...")
df_categories.to_csv(os.path.join(OUTPUT_DIR, 'gep_product_category.csv'), index=False)
df_tenderers.to_csv(os.path.join(OUTPUT_DIR, 'gep_tenderer.csv'), index=False)
df_tenders.to_csv(os.path.join(OUTPUT_DIR, 'gep_tender_basic_details.csv'), index=False)
df_work_items.to_csv(os.path.join(OUTPUT_DIR, 'gep_tender_work_items.csv'), index=False)
df_bids.to_csv(os.path.join(OUTPUT_DIR, 'gep_bids.csv'), index=False)

print("\n--- SCHEMA AND FINAL VERIFICATION ---")
for name, df in [("Categories", df_categories), 
                 ("Tenderers", df_tenderers), 
                 ("Tenders", df_tenders), 
                 ("Work Items", df_work_items), 
                 ("Bids", df_bids)]:
    print(f"\n{name} ({len(df)} rows):")
    print(df.dtypes)

print("\n--- SUMMARY FOR MARKDOWN ---")
print(f"Total tenders: {len(df_tenders)}")
print(f"Total bidders (incl. dupes): {len(df_tenderers)}")
print(f"Total valid bidders: {df_tenderers['tenderer_id'].nunique()}")
print(f"Total bids: {len(df_bids)}")
print(f"Unique organizations: {df_tenders['org_chain'].nunique()}")
print("Date range: Past 2 years")
print("Data fully successfully generated!")
