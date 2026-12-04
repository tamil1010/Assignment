district_data = {
    "Kovai": {
        "Hospitals":[{"name":"KMCH","speciality":"multispeciality","location":"Avinashi Road"}],
        "Food":[{"name":"Annapoorna","speciality":"South Indian FOod","location":"R.S Puram"}],
        "Shopping":[{"name": "Brookefields Mall","speciality":"All Items","location":"Dr.Krishnasamy Mudaliyar Road"}]
    },
    "Chennai": {
        "Hospitals":[{"name":"Apollo","speciality":"multispeciality","location":"Greans Road"}],
        "Food":[{"name":"Murugan","speciality":"Idli","location":"T.Nagar"}],
        "Shopping":[{"name": "Express Avenue Mall","speciality":"Cloths","location":"Royapettah"}]
    },
    "Erode": {
        "Hospitals":[{"name":"Gem Hospital","speciality":"Gastroenterology","location":"Perunduri Road"}],
        "Food":[{"name":"Amutha Surabhi","speciality":"Vegetarian","location":"Gopichettipalaiyam"}],
        "Shopping":[{"name": "Zudio ","speciality":"Cloths","location":"70 Agathiyar Street"}]
    },
    "Salem": {
        "Hospitals":[{"name":"Saravana Hospital","speciality":"multispeciality","location":"2nd Cross Street"}],
        "Food":[{"name":"Gugai","speciality":"Barbecue","location":"Trichy Main Road"}],
        "Shopping":[{"name": "Pookoodai Shopping Complex","speciality":"All Items","location":"Omalur Main Road"}]
    }
}


def orchestrator_agent(district,category):
    print("\nOrchestrator Agent:Processing.........")
    agents={
        "Hospitals":hos_agent,
        "Food":food_agent,
        "Shopping":shop_agent
    }
    if district not in district_data:
        return ("District not found")
    if category not in agents:
        return ("Category not found")
    return agents[category](district)
        

def hos_agent(district):
    print("\nHospital Agent:Processing.........")
    return district_data[district]["Hospitals"]


def food_agent(district):
    print("\nFood Agent:Processing.........")
    return district_data[district]["Food"]


def shop_agent(district):
    print("\nShopping Agent:Processing.........")
    return district_data[district]["Shopping"]


def display_res(res):
    if not res:
        print("No data found")
    for place in res:
        print("\n********************************************************")
        print("Name:",place["name"])
        print("Speciality:",place["speciality"])
        print("Location:",place["location"])
        print("\n********************************************************")


print("----------Smart District Application----------")
print("Available Districts:\n1.Kovai\n2.Chennai\n3.Erode\n4.Salem")
district = input("Enter the district name: ")
print("\nCategories:\n1.Hospitals\n2.Food\n3.Shopping")
category = input("Enter the category name: ")
res = orchestrator_agent(district, category)


if isinstance(res, list):
    display_res(res)
else:
    print(res)