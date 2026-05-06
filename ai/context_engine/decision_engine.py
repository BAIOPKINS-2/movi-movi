def filter_activities(activities, context):
    """
    Filtra SOLO attività impossibili (non quelle "non perfette")
    """
    valid = []

    for act in activities:

        # TEMPO (tolleranza +10 min)
        if act["duration"] > context["user"]["time"] + 10:
            continue

        # LOCATION (fallback intelligente)
        if act["location_type"] not in ["any", context["user"]["location"]]:
            continue

        # METEO (vincolo reale)
        if context["environment"]["weather"] == "rain" and act["location_type"] == "outdoor":
            continue

        valid.append(act)

    return valid


def score_activity(act, context):
    """
    Assegna punteggio all’attività
    """
    score = 0

    # =========================
    # GOAL (IMPORTANTISSIMO)
    # =========================
    if act["goal"] == context["user"]["goal"]:
        score += 5
    else:
        score += 1  # fallback → evita null

    # =========================
    # ENERGIA
    # =========================
    if context["user"]["energy"] == act["intensity"]:
        score += 3

    # =========================
    # STRESS
    # =========================
    if context["user"]["stress"] == "high" and act["intensity"] == "low":
        score += 3

    # =========================
    # TEMPO MATCH
    # =========================
    diff = abs(context["user"]["time"] - act["duration"])
    score += max(0, 3 - diff)

    # =========================
    # METEO BONUS
    # =========================
    if context["environment"]["weather"] == "sunny" and act["location_type"] == "outdoor":
        score += 2

    # =========================
    # PALESTRA VICINA
    # =========================
    if act["location_type"] == "gym" and len(context["nearby_gyms"]) > 0:
        score += 3

    # =========================
    # LOCATION MATCH
    # =========================
    if act["location_type"] == context["user"]["location"]:
        score += 2

    return score


def rank_activities(activities, context):
    """
    Ordina attività per punteggio
    """
    scored = []

    for act in activities:
        s = score_activity(act, context)
        scored.append((act, s))

    scored.sort(key=lambda x: x[1], reverse=True)

    return [x[0] for x in scored]


def get_activity_recommendation(context, activities):
    """
    Funzione principale AI
    """

    # =========================
    # FILTER
    # =========================
    valid = filter_activities(activities, context)

    print("DEBUG VALID:", len(valid))

    # 🔴 FALLBACK (CRITICO)
    if not valid:
        valid = activities  # usa tutto il dataset

    # =========================
    # RANK
    # =========================
    ranked = rank_activities(valid, context)

    print("DEBUG RANKED:", len(ranked))

    if not ranked:
        return {
            "activity": "Camminata leggera",
            "reason": "Nessuna attività perfetta trovata, ti propongo qualcosa di semplice",
            "alternatives": []
        }

    best = ranked[0]
    alternatives = ranked[1:3]

    # =========================
    # OUTPUT
    # =========================
    return {
        "activity": best.get("name", "Attività consigliata"),
        "reason": "Scelta in base al tuo stato attuale e al contesto",
        "alternatives": [a.get("name", "") for a in alternatives]
    }