from google import genai
from google.genai import types

client=genai.Client()  
MODEL="gemini-3.5-flash-lite" 


district_data ={
    "Kovai":{
        "Hospitals":[{"name":"KMCH","speciality":"Multispeciality","location":"Avinashi Road"}],
        "Food":[{"name":"Annapoorna","speciality":"South Indian FOod","location":"R.S. Puram"}],
        "Shopping":[{"name":"Brookefields Mall","speciality":"All Items","location":"Dr. Krishnasamy Mudaliyar Road"}],
    },
    "Chennai":{
        "Hospitals":[{"name":"Apollo","speciality":"Multispeciality","location":"Greans Road"}],
        "Food":[{"name":"Murugan","speciality":"Idli","location":"T.Nagar"}],
        "Shopping":[{"name":"Express Avenue Mall","speciality":"Cloths","location":"Royapettah"}],
    },
    "Erode": {
        "Hospitals":[{"name":"Gem Hospital","speciality":"Gastroenterology","location":"Perunduri Road"}],
        "Food":[{"name":"Amutha Surabhi","speciality":"Vegetarian","location":"Gopichettipalayam"}],
        "Shopping":[{"name":"Zudio","speciality":"Clothes","location":"70 Agathiyar Street"}],
    },
    "Salem": {
        "Hospitals":[{"name":"Saravana Hospital","speciality":"Multispeciality","location":"2nd Cross Street"}],
        "Food":[{"name":"Gugai","speciality":"Barbecue","location":"Trichy Main Road"}],
        "Shopping":[{"name":"Pookoodai Shopping Complex","speciality":"All Items","location":"Omalur Main Road"}],
    }
}



def make_search_tool(category):
    def search_places(district: str) -> dict:
        name = district.strip().title()
        print(f"[{category} Agent] -> using tool search_places(district='{name}')")
        if name not in district_data:
            return {"error": f"District not found. Available: {list(district_data)}"}
        return {"places": district_data[name][category]}
    return search_places


SPECIALISTS = {
    "Hospitals": "You are the Hospital Agent. Find hospitals using your tool and report name, speciality and location. "
                 "If the request mentions a medical need, point out which hospital's speciality fits. Never invent data.",
    "Food": "You are the Food Agent. Find restaurants using your tool and report name, speciality and location. "
            "Match the user's taste or diet if they mention one. Never invent data.",
    "Shopping": "You are the Shopping Agent. Find shopping places using your tool and report name, speciality and location. "
                "Match what the user wants to buy if they mention it. Never invent data."
}


def run_specialist(category, request):
    print(f"\n >> {category} Agent started")
    response = client.models.generate_content(
        model=MODEL,
        contents=request,
        config=types.GenerateContentConfig(
            system_instruction=SPECIALISTS[category],
            tools=[make_search_tool(category)],
        ),
    )
    return response.text


def ask_hospital_agent(request: str) -> str:
    return run_specialist("Hospitals", request)


def ask_food_agent(request: str) -> str:
    return run_specialist("Food", request)


def ask_shopping_agent(request: str) -> str:
    return run_specialist("Shopping", request)


ORCHESTRATOR_PROMPT = (
    "You are the Orchestrator of a Smart District assistant for these districts: Kovai, Chennai, Erode, Salem. "
    "Understand the user's request, decide which specialist agents are needed (one, several, or none), "
    "delegate to them, then combine their results into one clear, friendly answer. "
    "If the district is missing or unsupported, ask the user or say it is not available. "
    "Only use information returned by the agents."
)


def orchestrator_agent(user_query):
    print("\n>> Orchestrator Agent started")
    response = client.models.generate_content(
        model=MODEL,
        contents=user_query,
        config=types.GenerateContentConfig(
            system_instruction=ORCHESTRATOR_PROMPT,
            tools=[ask_hospital_agent, ask_food_agent, ask_shopping_agent],
        ),
    )
    return response.text


if __name__ == "__main__":
    print("----------Smart District Application----------")
    print("Ask Query")
    print("Type 'exit' to quit.\n")
    while True:
        query = input("You: ").strip()
        if query.lower() in ("exit", "quit"):
            break
        if not query:
            continue
        try:
            answer = orchestrator_agent(query)
            print("\n==================== ANSWER ====================")
            print(answer)
            print("================================================\n")
        except Exception as e:
            print(f"\nError: {e}\n")