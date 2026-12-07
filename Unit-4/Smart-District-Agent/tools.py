"""Three independent LangChain tools. Each only reads district_data (never invents)."""
from langchain_core.tools import tool
from district_data import district_data, normalize_district, SUPPORTED_DISTRICTS


def _search(district: str, category: str) -> dict:
    key = normalize_district(district)
    if key is None:
        return {
            "status": "unsupported_district",
            "district": district,
            "supported_districts": SUPPORTED_DISTRICTS,
            "results": [],
        }
    results = district_data[key].get(category, [])
    return {
        "status": "ok" if results else "no_data",
        "district": key,
        "category": category,
        "results": results,
    }


@tool
def search_hospitals(district: str) -> dict:
    """Search hospitals (name, speciality, location) in a district.
    Supported districts: Kovai, Chennai, Erode, Salem."""
    return _search(district, "hospitals")


@tool
def search_food(district: str) -> dict:
    """Search restaurants (name, food speciality, location) in a district.
    Supported districts: Kovai, Chennai, Erode, Salem."""
    return _search(district, "food")


@tool
def search_shopping(district: str) -> dict:
    """Search shopping places (name, categories available, location) in a district.
    Supported districts: Kovai, Chennai, Erode, Salem."""
    return _search(district, "shopping")


if __name__ == "__main__":
    # Quick independent test of the tools (no LLM needed)
    print(search_hospitals.invoke({"district": "Kovai"}))
    print(search_food.invoke({"district": "Madurai"}))
