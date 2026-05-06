import math


def calculate_distance(lat1, lon1, lat2, lon2):
    """Haversine formula -> distance in km."""
    R = 6371

    d_lat = math.radians(lat2 - lat1)
    d_lon = math.radians(lon2 - lon1)

    a = (
        math.sin(d_lat / 2) ** 2
        + math.cos(math.radians(lat1))
        * math.cos(math.radians(lat2))
        * math.sin(d_lon / 2) ** 2
    )

    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c


def find_nearby_gyms(user_lat, user_lon, gyms, radius_km=5):
    nearby = []

    if user_lat is None or user_lon is None:
        return nearby

    for gym in gyms:
        gym_lat = gym["latitude"]
        gym_lon = gym["longitude"]

        if gym_lat is None or gym_lon is None:
            continue

        dist = calculate_distance(user_lat, user_lon, gym_lat, gym_lon)

        if dist <= radius_km:
            gym_dict = dict(gym)
            gym_dict["distance"] = round(dist, 2)
            nearby.append(gym_dict)

    nearby.sort(key=lambda x: x["distance"])
    return nearby
