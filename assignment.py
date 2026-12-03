
import sys
import math
import random
import copy
import time



if len(sys.argv) != 3:
    print("Use the format : python file_name.py input.txt output.txt")
    sys.exit(1)

input_file = sys.argv[1]

with open(input_file, "r") as file:
    data = file.read().split()

i = 0

time_limit = float(data[i])
i += 1

Dmax = float(data[i])
i += 1

wd = float(data[i])
vd = float(data[i + 1])
wp = float(data[i + 2])
vp = float(data[i + 3])
wo = float(data[i + 4])
vo = float(data[i + 5])
i += 6

C = int(data[i])
i += 1

cities = []

for j in range(C):
    x = float(data[i])
    y = float(data[i + 1])
    i += 2
    cities.append((x, y))

V = int(data[i])
i += 1

villages = []

for j in range(V):
    x = float(data[i])
    y = float(data[i + 1])
    n = int(data[i + 2])
    i += 3
    villages.append((x, y, n))

H = int(data[i])
i += 1

helicopters = []

for j in range(H):
    home = int(data[i])
    wcap = float(data[i + 1])
    dcap = float(data[i + 2])
    F = float(data[i + 3])
    alpha = float(data[i + 4])
    i += 5

    helicopters.append((home, wcap, dcap, F, alpha))



 
def distance(x1, y1, x2, y2):

    dist = math.sqrt(
        (x2 - x1)**2 + (y2 - y1)**2
    )

    return dist


def distance_search_space(cities, villages):

    matrix = []

    for city in cities:

        row = []

        for village in villages:

            d = distance(
                city[0], city[1],
                village[0], village[1]
            )

            row.append(d)

        matrix.append(row)

    return matrix


def trip_distance(home_city, village_order, cities, villages):

    if len(village_order) == 0:
        return 0

    total_dist = 0

    home = cities[home_city]
    first = villages[village_order[0]]

    total_dist += distance(
        home[0], home[1],
        first[0], first[1]
    )

    for i in range(1, len(village_order)):

        previous = villages[village_order[i - 1]]
        current = villages[village_order[i]]

        total_dist += distance(
            previous[0], previous[1],
            current[0], current[1]
        )

    last = villages[village_order[-1]]

    total_dist += distance(
        last[0], last[1],
        home[0], home[1]
    )

    return total_dist




def village_value(n, dry, wet, other):

    meal_limit = 9 * n

    wet_used = min(wet, meal_limit)

    remaining = meal_limit - wet_used

    dry_used = min(dry, remaining)

    other_used = min(other, n)

    value = (
        dry_used * vd +
        wet_used * vp +
        other_used * vo
    )

    return value


def trip_cost(distance_value, F, alpha):

    cost = F + alpha * distance_value

    return cost




def validate_trip(trip, helicopter, cities, villages,wd, wp, wo):

    home = trip["home"]
    route = trip["route"]
    pickup = trip["pickup"]
    deliveries = trip["deliveries"]

    if home < 0 or home >= len(cities):
        return False

    if len(route) == 0:
        return False

    for village in route:

        if village < 0 or village >= len(villages):
            return False

    if len(pickup) != 3:
        return False

    if any(quantity < 0 for quantity in pickup):
        return False

    total_weight = (
        pickup[0] * wd +
        pickup[1] * wp +
        pickup[2] * wo
    )

    if total_weight > helicopter[1]:
        return False

    route_distance = trip_distance(
        home, route, cities, villages
    )

    if route_distance > helicopter[2]:
        return False

    total_dry = 0
    total_wet = 0
    total_other = 0

    for delivery in deliveries:

        village_id = delivery[0]

        if village_id not in route:
            return False

        if any(quantity < 0 for quantity in delivery[1:]):
            return False

        total_dry += delivery[1]
        total_wet += delivery[2]
        total_other += delivery[3]

    if total_dry > pickup[0]:
        return False

    if total_wet > pickup[1]:
        return False

    if total_other > pickup[2]:
        return False

    return True




def helicopter_distance(plan, helicopter_id,cities, villages):

    total_distance = 0

    for trip in plan:

        if trip["helicopter"] == helicopter_id:

            total_distance += trip_distance(
                trip["home"],
                trip["route"],
                cities,
                villages
            )

    if total_distance > Dmax:
        return False

    return True




def village_delivery(plan, villages):

    for v in range(len(villages)):

        population = villages[v][2]

        total_dry = 0
        total_wet = 0
        total_other = 0

        for trip in plan:

            for delivery in trip["deliveries"]:

                if delivery[0] == v:

                    total_dry += delivery[1]
                    total_wet += delivery[2]
                    total_other += delivery[3]

        if total_dry + total_wet > 9 * population:
            return False

        if total_other > population:
            return False

    return True




def validate_plan(plan, cities, villages, helicopters,wd, wp, wo):

    for trip in plan:

        helicopter_id = trip["helicopter"]

        if helicopter_id < 0 or helicopter_id >= len(helicopters):
            return False

        helicopter = helicopters[helicopter_id]

        if trip["home"] != helicopter[0] - 1:
            return False

        if not validate_trip(
            trip, helicopter, cities, villages,
            wd, wp, wo
        ):
            return False

    for h in range(len(helicopters)):

        if not helicopter_distance(
            plan, h, cities, villages
        ):
            return False

    if not village_delivery(plan, villages):
        return False

    return True




def village_demand(villages):

    demand = []

    for village in villages:

        population = village[2]

        dry = 9 * population
        wet = 0
        other = population

        demand.append([dry, wet, other])

    return demand

def multi_village_demand(villages):

    demand = []

    for village in villages:

        population = village[2]

        meals = 9 * population
        other = population

        demand.append([meals, other])

    return demand

def allocate_meals(meal_count, available_weight,wd, wp, vd, vp):

    dry = meal_count
    wet = 0

    if vp > vd and wp > wd:

        extra_weight = available_weight - meal_count * wd

        if extra_weight > 0:

            wet = min(
                meal_count,
                int(extra_weight / (wp - wd))
            )

            dry = meal_count - wet

    elif vp > vd and wp <= wd:

        wet = meal_count
        dry = 0

    return dry, wet

def allocate_route_deliveries(route, remaining,wcap, wd, wp, wo, vd, vp):

    deliveries = []

    for v in route:
        deliveries.append([v, 0, 0, 0])

    remaining_weight = wcap

    
    for delivery in deliveries:

        v = delivery[0]

        other = min(
            remaining[v][1],
            int(remaining_weight / wo)
        )

        delivery[3] = other
        remaining_weight -= other * wo

    
    for delivery in deliveries:

        v = delivery[0]

        dry = min(
            remaining[v][0],
            int(remaining_weight / wd)
        )

        delivery[1] = dry
        remaining_weight -= dry * wd

    
    if vp > vd and wp > wd:

        for delivery in deliveries:

            extra_weight = wp - wd

            wet = min(
                delivery[1],
                int(remaining_weight / extra_weight)
            )

            delivery[1] -= wet
            delivery[2] += wet

            remaining_weight -= wet * extra_weight

    
    for delivery in deliveries:

        v = delivery[0]

        remaining[v][0] -= delivery[1] + delivery[2]
        remaining[v][1] -= delivery[3]

    return [
        (d[0], d[1], d[2], d[3])
        for d in deliveries
    ]
    



def feasible_trip(helicopter_id, village_id,remaining_demand, helicopters,cities, villages, wd, wp, wo):
    helicopter = helicopters[helicopter_id]

    home = helicopter[0] - 1
    wcap = helicopter[1]
    dcap = helicopter[2]

    route = [village_id]

    route_distance = trip_distance(home, route, cities, villages)

    if route_distance > dcap:
        return None

    weights = [wd, wp, wo]
    quantities = [0, 0, 0]

    remaining_weight = wcap

    values = [vd, vp, vo]

    order = sorted(
        range(3),
        key=lambda i: values[i] / weights[i],
        reverse=True
    )

    for i in order:

        count = min(
            remaining_demand[i],
            int(remaining_weight / weights[i])
        )

        quantities[i] = count

        remaining_weight -= count * weights[i]

    if sum(quantities) == 0:
        return None

    trip = {
        "helicopter": helicopter_id,
        "home": home,
        "route": route,
        "pickup": quantities,
        "deliveries": [
            (
                village_id,
                quantities[0],
                quantities[1],
                quantities[2]
            )
        ]
    }

    return trip

def feasible_multi_trip(helicopter_id, route,
                        deliveries, helicopters,
                        cities, villages, wd, wp, wo):

    helicopter = helicopters[helicopter_id]

    home = helicopter[0] - 1

    route_distance = trip_distance(
        home, route, cities, villages
    )

    if route_distance > helicopter[2]:
        return None

    pickup = [0, 0, 0]

    for delivery in deliveries:

        for i in range(3):
            pickup[i] += delivery[i + 1]

    total_weight = (
        pickup[0] * wd +
        pickup[1] * wp +
        pickup[2] * wo
    )

    if total_weight > helicopter[1]:
        return None

    trip = {
        "helicopter": helicopter_id,
        "home": home,
        "route": route,
        "pickup": pickup,
        "deliveries": deliveries
    }

    if not validate_multi_village_trip(
        trip, helicopters, cities, villages,
        wd, wp, wo
    ):
        return None

    return trip



def initial_plan(helicopters, cities, villages,wd, wp, wo):

    remaining = village_demand(villages)

    plan = []

    for h in range(len(helicopters)):

        helicopter = helicopters[h]
        total_distance = 0

        for v in range(len(villages)):

            while sum(remaining[v]) > 0:

                trip = feasible_trip(
                    h, v, remaining[v],
                    helicopters, cities, villages,
                    wd, wp, wo
                )

                if trip is None:
                    break

                route_distance = trip_distance(
                    trip["home"],
                    trip["route"],
                    cities, villages
                )

                if total_distance + route_distance > Dmax:
                    break

                trip_value = village_value(
                    villages[v][2],
                    trip["pickup"][0],
                    trip["pickup"][1],
                    trip["pickup"][2]
                )

                expense = trip_cost(
                    route_distance,
                    helicopter[3],
                    helicopter[4]
                )

                if trip_value <= expense:
                    break

                plan.append(trip)

                total_distance += route_distance

                for i in range(3):
                    remaining[v][i] -= trip["pickup"][i]

    return plan

def initial_multi_plan(helicopters, cities, villages, wd, wp, wo):

    remaining = multi_village_demand(villages)
    plan = []

    start_time = time.time()

    while time.time() - start_time < time_limit:

        best_trip = None
        best_remaining = None
        best_gain = 0

        old_score = objective(
            plan, cities, villages, helicopters
        )

        for h in range(len(helicopters)):

            routes = []

            for i in range(len(villages)):
                for j in range(len(villages)):
                    if i != j:
                        routes.append([i, j])

            for i in range(len(villages)):
                routes.append([i])

            for route in routes:

                if any(sum(remaining[v]) <= 0 for v in route):
                    continue

                trial_remaining = copy.deepcopy(remaining)

                deliveries = allocate_route_deliveries(
                    route,
                    trial_remaining,
                    helicopters[h][1],
                    wd, wp, wo, vd, vp
                )

                trip = feasible_multi_trip(
                    h, route, deliveries,
                    helicopters, cities, villages,
                    wd, wp, wo
                )

                if trip is None:
                    continue

                candidate_plan = plan + [trip]

                if not validate_plan(
                    candidate_plan, cities, villages,
                    helicopters, wd, wp, wo
                ):
                    continue

                new_score = objective(
                    candidate_plan, cities, villages, helicopters
                )

                gain = new_score - old_score

                if gain > best_gain:
                    best_gain = gain
                    best_trip = trip
                    best_remaining = trial_remaining

        if best_trip is None:
            break

        plan.append(best_trip)
        remaining = best_remaining

    return plan

def create_multi_village_trip(helicopter_id, route,deliveries, helicopters):

    helicopter = helicopters[helicopter_id]
    home = helicopter[0] - 1

    dry = 0
    wet = 0
    other = 0

    for delivery in deliveries:
        dry += delivery[1]
        wet += delivery[2]
        other += delivery[3]

    trip = {
        "helicopter": helicopter_id,
        "home": home,
        "route": route,
        "pickup": [dry, wet, other],
        "deliveries": deliveries
    }

    return trip

def validate_multi_village_trip(trip, helicopters,cities, villages, wd, wp, wo):

    h = trip["helicopter"]
    helicopter = helicopters[h]

    route = trip["route"]
    pickup = trip["pickup"]

    if len(route) == 0:
        return False

    for v in route:
        if v < 0 or v >= len(villages):
            return False

    weight = (pickup[0] * wd +
              pickup[1] * wp +
              pickup[2] * wo)

    if weight > helicopter[1]:
        return False

    distance_value = trip_distance(
        trip["home"], route, cities, villages
    )

    if distance_value > helicopter[2]:
        return False

    delivered = [0, 0, 0]

    for delivery in trip["deliveries"]:

        village_id = delivery[0]

        if village_id not in route:
            return False

        for i in range(1, 4):
            if delivery[i] < 0:
                return False

            delivered[i - 1] += delivery[i]

    for i in range(3):
        if delivered[i] > pickup[i]:
            return False

    return True

def heuristic_search(helicopters, cities, villages, wd, wp, wo):

    remaining_demand = village_demand(villages)
    plan = []

    while True:

        best_trip = None
        best_priority = 0

        for h in range(len(helicopters)):
            for v in range(len(villages)):

                trip = feasible_trip(
                    h, v, remaining_demand[v],
                    helicopters, cities, villages,
                    wd, wp, wo
                )

                if trip is None:
                    continue

                test_plan = plan + [trip]

                if not validate_plan(
                    test_plan, cities, villages,
                    helicopters, wd, wp, wo
                ):
                    continue

                distance_value = trip_distance(
                    trip["home"], trip["route"],
                    cities, villages
                )

                village_id, dry, wet, other = trip["deliveries"][0]

                value = village_value(
                    villages[village_id][2],
                    dry, wet, other
                )

                cost = trip_cost(
                    distance_value,
                    helicopters[h][3],
                    helicopters[h][4]
                )

                profit = value - cost

                if profit <= 0:
                    continue

                priority = profit / max(distance_value, 1)

                if priority > best_priority:
                    best_priority = priority
                    best_trip = trip

        if best_trip is None:
            break

        plan.append(best_trip)

        for village_id, dry, wet, other in best_trip["deliveries"]:
            remaining_demand[village_id][0] -= dry
            remaining_demand[village_id][1] -= wet
            remaining_demand[village_id][2] -= other

    return plan

def branch_and_bound(helicopters, cities, villages,
                     wd, wp, wo):

    best_plan = []
    best_score = 0

    remaining = village_demand(villages)

    def search(plan, remaining):

        nonlocal best_plan, best_score

        current_score = objective(
            plan, cities, villages, helicopters
        )

        if current_score > best_score:
            best_score = current_score
            best_plan = copy.deepcopy(plan)

        remaining_value = 0

        for v in range(len(villages)):
            remaining_value += (
                remaining[v][0] * vd
                + remaining[v][1] * vp
                + remaining[v][2] * vo
            )

        upper_bound = current_score + remaining_value

        
        if upper_bound <= best_score:
            return

        
        for h in range(len(helicopters)):
            for v in range(len(villages)):

                if sum(remaining[v]) == 0:
                    continue

                trip = feasible_trip(
                    h, v, remaining[v],
                    helicopters, cities, villages,
                    wd, wp, wo
                )

                if trip is None:
                    continue

                new_plan = plan + [trip]

                if not validate_plan(
                    new_plan, cities, villages,
                    helicopters, wd, wp, wo
                ):
                    continue

                new_remaining = copy.deepcopy(remaining)

                for village_id, dry, wet, other in trip["deliveries"]:
                    new_remaining[village_id][0] -= dry
                    new_remaining[village_id][1] -= wet
                    new_remaining[village_id][2] -= other

                search(new_plan, new_remaining)

    search([], remaining)

    return best_plan, best_score



def objective(plan, cities, villages, helicopters):

    total_value = 0
    total_cost = 0

    for v in range(len(villages)):

        dry = 0
        wet = 0
        other = 0

        for trip in plan:

            for delivery in trip["deliveries"]:

                if delivery[0] == v:

                    dry += delivery[1]
                    wet += delivery[2]
                    other += delivery[3]

        population = villages[v][2]

        total_value += village_value(
            population, dry, wet, other
        )

    for trip in plan:

        helicopter = helicopters[trip["helicopter"]]

        F = helicopter[3]
        alpha = helicopter[4]

        route_distance = trip_distance(
            trip["home"],
            trip["route"],
            cities,
            villages
        )

        total_cost += trip_cost(
            route_distance, F, alpha
        )

    return total_value - total_cost



def generate_neighbour(plan):
    new_plan = copy.deepcopy(plan)

    if len(new_plan) == 0:
        return new_plan

    trip_index = random.randint(0, len(new_plan) - 1)
    trip = new_plan[trip_index]

    if len(trip["deliveries"]) == 0:
        return new_plan

    delivery_index = random.randint(0, len(trip["deliveries"]) - 1)

    village_id, dry, wet, other = trip["deliveries"][delivery_index]

    change = random.choice([-100, 100])
    package_type = random.randint(0, 2)

    if package_type == 0:
        dry = max(0, dry + change)
    elif package_type == 1:
        wet = max(0, wet + change)
    else:
        other = max(0, other + change)

    trip["deliveries"][delivery_index] = (
        village_id, dry, wet, other
    )

    trip["pickup"] = [dry, wet, other]

    return new_plan

def change_helicopter(plan, helicopters):
    new_plan = copy.deepcopy(plan)

    if len(new_plan) == 0:
        return new_plan

    trip_index = random.randint(0, len(new_plan) - 1)
    trip = new_plan[trip_index]

    new_helicopter = random.randint(0, len(helicopters) - 1)

    trip["helicopter"] = new_helicopter
    trip["home"] = helicopters[new_helicopter][0] - 1

    return new_plan

def local_search(initial, cities, villages, helicopters,wd, wp, wo, time_limit):

    current_plan = copy.deepcopy(initial)
    current_score = objective(
        current_plan, cities, villages, helicopters
    )

    best_plan = copy.deepcopy(current_plan)
    best_score = current_score

    start_time = time.time()

    while time.time() - start_time < time_limit:

        move = random.randint(1, 2)
        if move == 1:
            neighbour = generate_neighbour(current_plan)
        else:
            neighbour = change_helicopter(current_plan, helicopters)

        if validate_plan(
            neighbour, cities, villages,
            helicopters, wd, wp, wo
        ):

            neighbour_score = objective(
                neighbour, cities, villages, helicopters
            )

            if neighbour_score > current_score:
                current_plan = neighbour
                current_score = neighbour_score

            if neighbour_score > best_score:
                best_plan = copy.deepcopy(neighbour)
                best_score = neighbour_score

    return best_plan, best_score

def write_output(plan, helicopters, output_file):

    with open(output_file, "w") as file:

        for h in range(len(helicopters)):

            helicopter_trips = []

            for trip in plan:
                if trip["helicopter"] == h:
                    helicopter_trips.append(trip)

            file.write(
                str(h + 1) + " " +
                str(len(helicopter_trips)) + "\n"
            )

            for trip in helicopter_trips:

                values = []

                
                values.extend(trip["pickup"])

                
                values.append(len(trip["route"]))

                
                delivery_map = {}

                for village_id, dry, wet, other in trip["deliveries"]:

                    if village_id not in delivery_map:
                        delivery_map[village_id] = [0, 0, 0]

                    delivery_map[village_id][0] += dry
                    delivery_map[village_id][1] += wet
                    delivery_map[village_id][2] += other

                for village_id in trip["route"]:

                    values.append(village_id + 1)

                    delivery = delivery_map.get(
                        village_id, [0, 0, 0]
                    )

                    values.extend(delivery)

                file.write(
                    " ".join(map(str, values)) + "\n"
                )

            
            file.write("-1\n")




plan = initial_plan(helicopters, cities, villages,wd, wp, wo)

best_plan, best_score = local_search(plan, cities, villages, helicopters,wd, wp, wo, time_limit)

heuristic_plan = heuristic_search(helicopters, cities, villages, wd, wp, wo)

bb_plan, bb_score = branch_and_bound(helicopters, cities, villages,wd, wp, wo)

multi_plan = initial_multi_plan(helicopters, cities, villages,wd, wp, wo)

candidate_plans = [
    plan,
    best_plan, 
    heuristic_plan,
    bb_plan
]

final_plan = max(
    [plan, best_plan, heuristic_plan, bb_plan, multi_plan],
    key=lambda p: objective(p, cities, villages, helicopters)
)

write_output(final_plan,helicopters,sys.argv[2])

print("\nOutput file created successfully!")

