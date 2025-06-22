import firebase_admin
from firebase_admin import credentials, firestore
import json
import re
import os

# Config
FIREBASE_KEY_PATH = "firebase_key.json"
STATE_NAME = "Karnataka"
STATE_SCHEMES_FILE = "karnataka_schemes_detailed.json"
CENTRAL_SCHEMES_FOLDER = "central_schemes"

# Initialize Firebase
if not firebase_admin._apps:
    cred = credentials.Certificate(FIREBASE_KEY_PATH)
    firebase_admin.initialize_app(cred)

db = firestore.client()

# Helper to sanitize Firestore document IDs
def sanitize_for_firestore_id(text):
    return re.sub(r'[.#$/\[\]]+', '-', text.strip())[:100]

# Convert text to list and remove duplicates
def split_into_list(text):
    if not text or not isinstance(text, str):
        return []

    lines = [line.strip() for line in text.split('\n') if line.strip()]
    seen = set()
    unique_lines = []
    for line in lines:
        if line not in seen:
            seen.add(line)
            unique_lines.append(line)
    return unique_lines

# Upload State Schemes (e.g., Karnataka)
def upload_state_schemes(state_name, file_path):
    if not os.path.exists(file_path):
        print(f"❌ State file not found: {file_path}")
        return

    with open(file_path, encoding="utf-8") as f:
        schemes = json.load(f)

    print(f"📤 Uploading {len(schemes)} schemes for {state_name}...")

    state_doc = db.collection("schemes").document(state_name)
    state_doc.set({
        "state": state_name,
        "scheme_count": len(schemes)
    })

    schemes_collection = state_doc.collection("schemes")

    for scheme in schemes:
        title = scheme.get("Title", "Unknown Scheme")
        doc_id = sanitize_for_firestore_id(title)

        doc_data = {
            "Title": title,
            "Description": scheme.get("Description", ""),
            "Tags": scheme.get("Tags", ""),
            "Link": scheme.get("Link", ""),
            "Details": split_into_list(scheme.get("Details", "")),
            "Benefits": split_into_list(scheme.get("Benefits", "")),
            "Eligibility": split_into_list(scheme.get("Eligibility", "")),
            "Application Process": split_into_list(scheme.get("Application Process", "")),
            "Documents Required": split_into_list(scheme.get("Documents Required", ""))
        }

        exclusions = scheme.get("Exclusions", "")
        if exclusions and "is not present" not in exclusions and "❌ Failed" not in exclusions:
            doc_data["Exclusions"] = split_into_list(exclusions)

        schemes_collection.document(doc_id).set(doc_data)
        print(f"✅ Uploaded: {title}")

# Upload Central Schemes by Ministry
def upload_central_schemes(folder_path):
    if not os.path.exists(folder_path):
        print(f"❌ Central schemes folder not found: {folder_path}")
        return

    for file in os.listdir(folder_path):
        if not file.endswith(".json"):
            continue

        ministry = file.replace(".json", "")
        file_path = os.path.join(folder_path, file)

        with open(file_path, encoding="utf-8") as f:
            schemes = json.load(f)

        print(f"\n📤 Uploading {len(schemes)} schemes for Central → {ministry}...")

        ministry_doc = db.collection("schemes").document("Central").collection("ministries").document(ministry)
        ministry_doc.set({
            "ministry": ministry,
            "scheme_count": len(schemes)
        })

        schemes_collection = ministry_doc.collection("schemes")

        for scheme in schemes:
            title = scheme.get("Title", "Unknown Scheme")
            doc_id = sanitize_for_firestore_id(title)

            doc_data = {
                "Title": title,
                "Description": scheme.get("Description", ""),
                "Tags": scheme.get("Tags", ""),
                "Link": scheme.get("Link", ""),
                "Details": split_into_list(scheme.get("Details", "")),
                "Benefits": split_into_list(scheme.get("Benefits", "")),
                "Eligibility": split_into_list(scheme.get("Eligibility", "")),
                "Application Process": split_into_list(scheme.get("Application Process", "")),
                "Documents Required": split_into_list(scheme.get("Documents Required", ""))
            }

            exclusions = scheme.get("Exclusions", "")
            if exclusions and "is not present" not in exclusions and "❌ Failed" not in exclusions:
                doc_data["Exclusions"] = split_into_list(exclusions)

            schemes_collection.document(doc_id).set(doc_data)
            print(f"✅ Uploaded: {title}")

# Run both uploads
if __name__ == "__main__":
    upload_state_schemes(STATE_NAME, STATE_SCHEMES_FILE)
    upload_central_schemes(CENTRAL_SCHEMES_FOLDER)
    print("\n🎉 All schemes (state + central) uploaded to Firestore.")
