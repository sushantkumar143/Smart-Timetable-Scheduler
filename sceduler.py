import random
import pandas as pd

# -----------------------------
# INPUT DATA (You can load CSVs)
# -----------------------------

faculty = {
    "F01": {"name": "Sharma", "qualified": ["DBMS", "AI"], "max_load": 10},
    "F02": {"name": "Mehta", "qualified": ["ML", "Stats"], "max_load": 10},
    "F03": {"name": "Kiran", "qualified": ["OS Lab"], "max_load": 6},
}

rooms = {
    "R101": {"capacity": 60, "type": "Class"},
    "R102": {"capacity": 40, "type": "Class"},
    "LAB1": {"capacity": 40, "type": "Lab"},
}

courses = {
    "DBMS": {"hours": 4, "is_lab": False, "faculty": ["F01"]},
    "ML": {"hours": 4, "is_lab": False, "faculty": ["F02"]},
    "OS Lab": {"hours": 2, "is_lab": True, "faculty": ["F03"]},
}

sections = {
    "CSE-A": 58,
    "CSE-B": 55
}

timeslots = [
    "Mon-9", "Mon-10", "Mon-11", "Mon-12",
    "Tue-9", "Tue-10", "Tue-11", "Tue-12",
    "Wed-9", "Wed-10", "Wed-11", "Wed-12"
]

# -------------------------------------------------
# CHROMOSOME = List of assignments for each class
# (section, course, faculty, room, slot)
# -------------------------------------------------

def generate_random_timetable():
    timetable = []

    for section in sections:
        for course, details in courses.items():
            for h in range(details["hours"]):
                faculty_choice = random.choice(details["faculty"])
                
                # Choose correct room type
                possible_rooms = [r for r in rooms if 
                    (rooms[r]["type"] == "Lab") == details["is_lab"]]
                
                room_choice = random.choice(possible_rooms)
                slot_choice = random.choice(timeslots)

                timetable.append({
                    "section": section,
                    "course": course,
                    "faculty": faculty_choice,
                    "room": room_choice,
                    "slot": slot_choice
                })

    return timetable

# -----------------------------------------
# FITNESS FUNCTION
# Higher score = better timetable
# -----------------------------------------

def fitness(timetable):
    score = 1000  # start with perfect score

    # Track clashes
    faculty_slots = {}
    room_slots = {}
    section_slots = {}

    for entry in timetable:
        fac = entry["faculty"]
        room = entry["room"]
        sec = entry["section"]
        slot = entry["slot"]

        # Faculty clash
        key = (fac, slot)
        if key in faculty_slots:
            score -= 50  # big penalty
        else:
            faculty_slots[key] = True

        # Room clash
        key = (room, slot)
        if key in room_slots:
            score -= 50
        else:
            room_slots[key] = True

        # Section clash
        key = (sec, slot)
        if key in section_slots:
            score -= 50
        else:
            section_slots[key] = True

        # Capacity constraint
        if sections[sec] > rooms[room]["capacity"]:
            score -= 20

    return score

# ----------------------
# GENETIC ALGORITHM
# ----------------------

def crossover(parent1, parent2):
    cut = len(parent1) // 2
    child = parent1[:cut] + parent2[cut:]
    return child


def mutate(timetable):
    entry = random.choice(timetable)
    entry["slot"] = random.choice(timeslots)
    return timetable


def genetic_algorithm(generations=200, population_size=20):
    population = [generate_random_timetable() for _ in range(population_size)]

    for gen in range(generations):
        population = sorted(population, key=lambda x: -fitness(x))

        if fitness(population[0]) > 950:
            print(f"Optimal timetable found at generation {gen}")
            break

        next_gen = population[:5]  # elitism

        while len(next_gen) < population_size:
            p1 = random.choice(population[:10])
            p2 = random.choice(population[:10])
            child = crossover(p1, p2)
            if random.random() < 0.2:
                child = mutate(child)
            next_gen.append(child)

        population = next_gen

    return population[0]


# ----------------------
# RUN THE SCHEDULER
# ----------------------

best_timetable = genetic_algorithm()

df = pd.DataFrame(best_timetable)
df.to_csv("final_timetable.csv", index=False)

print("Timetable generation complete! Check file: final_timetable.csv")
