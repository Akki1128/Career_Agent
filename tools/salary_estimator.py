# tools/salary_estimator.py

def estimate_salary(title: str, location: str, years: int):
    """
    Tool: Salary Estimator

    - Rough heuristic base salary by role.
    - Adjusted by years of experience and cost of living for location.
    - Returns only numeric values; LLM will interpret and explain later.
    """

    base_by_role = {
        "software engineer": 100000,
        "data scientist": 115000,
        "ml engineer": 130000,
    }

    base = base_by_role.get(title.lower(), 90000)

    # 8% bump per year of experience (toy model)
    multiplier = 1 + (years * 0.08)

    # Simple COL adjustment for a couple of cities
    high_cost_cities = ["san francisco", "new york", "new york city", "sf"]
    cost_factor = 1.2 if location.lower() in high_cost_cities else 1.0

    low = int(base * multiplier * cost_factor)
    high = int(low * 1.2)

    return {
        "base_role_salary": base,
        "low": low,
        "high": high,
        "location": location,
        "years_experience": years,
        "role": title,
    }
