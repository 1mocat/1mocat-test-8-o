#!/usr/bin/env python3
"""Generate organization.json from the CSV files in orgjson/data."""

import csv
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
OUTPUT = ROOT / "organization.json"


def read_csv(filename):
    with (DATA / filename).open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))


def build_organization():
    department_rows = read_csv("departments.csv")
    employee_rows = read_csv("employees.csv")
    project_rows = read_csv("projects.csv")

    employees_by_department = {row["id"]: [] for row in department_rows}
    all_employees = []
    skill_counts = Counter()
    years_of_service = []

    for row in employee_rows:
        skills = [skill.strip() for skill in row["skills"].split(";") if skill.strip()]
        years = int(row["years_of_service"])
        employee = {
            "id": row["id"],
            "name": row["name"],
            "position": row["position"],
            "skills": skills,
            "years_of_service": years,
        }
        employees_by_department[row["department_id"]].append(employee)
        all_employees.append(employee)
        skill_counts.update(skills)
        years_of_service.append(years)

    projects_by_department = {row["id"]: [] for row in department_rows}
    project_status_counts = Counter()
    for row in project_rows:
        projects_by_department[row["department_id"]].append(
            {
                "name": row["name"],
                "status": row["status"],
                "members": [member.strip() for member in row["member_ids"].split(";") if member.strip()],
                "deadline": row["deadline"],
            }
        )
        project_status_counts[row["status"]] += 1

    departments = []
    for row in department_rows:
        department_id = row["id"]
        departments.append(
            {
                "id": department_id,
                "name": row["name"],
                "budget": float(row["budget"]),
                "employees": employees_by_department[department_id],
                "projects": projects_by_department[department_id],
            }
        )

    budgets = [department["budget"] for department in departments]
    return {
        "metadata": {
            "version": "1.0.0",
            "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
            "generator": "generate_organization.py",
        },
        "organization": {
            "name": "Example Organization",
            "founded": "2000-01-01",
            "departments": departments,
        },
        "statistics": {
            "averageDepartmentBudget": sum(budgets) / len(budgets) if budgets else 0,
            "totalEmployees": len(all_employees),
            "skillDistribution": dict(sorted(skill_counts.items())),
            "departmentSizes": {
                department["name"]: len(department["employees"]) for department in departments
            },
            "projectStatusDistribution": dict(sorted(project_status_counts.items())),
            "averageYearsOfService": (
                sum(years_of_service) / len(years_of_service) if years_of_service else 0
            ),
        },
    }


def main():
    organization = build_organization()
    OUTPUT.write_text(json.dumps(organization, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {OUTPUT}")


if __name__ == "__main__":
    main()
