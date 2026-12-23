import csv
import json
import os

import requests

CSV_FILE = "students.csv"
SAMPLE_API_FILE = "sample_api.json"          
OUTPUT_FILE = "combined_students.json"
API_URL = "https://jsonplaceholder.typicode.com/users/{}"
SUBJECTS = ["math", "science", "english", "computer"]

# ---------------------------------------------------------------- CSV reading
def read_students(filename):
    """Read the CSV and return a list of student dictionaries."""
    students = []                                    # list of dicts
    with open(filename, newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            student = {"id": int(row["id"]), "name": row["name"].strip()}
            student["marks"] = {sub: int(row[sub]) for sub in SUBJECTS}
            students.append(student)
    return students

# ---------------------------------------------------------------- Calculations
def calculate_total(marks):
    """Return the sum of all subject marks."""
    return sum(marks.values())

def calculate_percentage(total, max_marks):
    return round(total / max_marks * 100, 2)

def assign_grade(percentage):
    """Convert a percentage to a letter grade."""
    if percentage >= 90:
        return "A+"
    elif percentage >= 80:
        return "A"
    elif percentage >= 70:
        return "B"
    elif percentage >= 60:
        return "C"
    elif percentage >= 50:
        return "D"
    return "F"

def process_students(students):
    """Add total, percentage, grade and pass/fail status to each student."""
    max_marks = len(SUBJECTS) * 100
    for s in students:
        s["total"] = calculate_total(s["marks"])
        s["percentage"] = calculate_percentage(s["total"], max_marks)
        s["grade"] = assign_grade(s["percentage"])
        s["result"] = "Fail" if s["grade"] == "F" else "Pass"
    return students

# ---------------------------------------------------------------- API / JSON
def load_sample_data():
    """Load the local sample JSON (list of user objects) as a fallback."""
    with open(SAMPLE_API_FILE, encoding="utf-8") as file:
        return json.load(file)

def fetch_api_data(student_id, sample_data):
    """Fetch extra info for a student from the REST API; fall back to sample."""
    try:
        response = requests.get(API_URL.format(student_id), timeout=5)
        response.raise_for_status()                  # raise on 4xx / 5xx
        data = response.json()                       # parse JSON -> dict
        source = "API"
    except (requests.RequestException, ValueError):
        data = next((u for u in sample_data if u["id"] == student_id), {})
        source = "sample file"

    return {
        "email": data.get("email", "N/A"),
        "phone": data.get("phone", "N/A"),
        "city": data.get("address", {}).get("city", "N/A"),
        "company": data.get("company", {}).get("name", "N/A"),
        "data_source": source,
    }

def combine_data(students):
    """Merge API data into each student record."""
    sample_data = load_sample_data() if os.path.exists(SAMPLE_API_FILE) else []
    for s in students:
        s["extra_info"] = fetch_api_data(s["id"], sample_data)
    return students

def save_json(data, filename):
    with open(filename, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)

# ---------------------------------------------------------------- Main
def main():
    students = read_students(CSV_FILE)
    students = process_students(students)
    students = combine_data(students)
    save_json(students, OUTPUT_FILE)

    # Console summary
    print(f"{'ID':<4}{'Name':<16}{'Total':<7}{'%':<8}{'Grade':<7}{'Result':<8}{'City'}")
    print("-" * 62)
    for s in students:
        print(f"{s['id']:<4}{s['name']:<16}{s['total']:<7}{s['percentage']:<8}"
              f"{s['grade']:<7}{s['result']:<8}{s['extra_info']['city']}")

    topper = max(students, key=lambda s: s["total"])
    print(f"\nTopper: {topper['name']} ({topper['total']}/400)")
    print(f"Data source used: {students[0]['extra_info']['data_source']}")
    print(f"Combined result saved to '{OUTPUT_FILE}'")

if __name__ == "__main__":
    main()