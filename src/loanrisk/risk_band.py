"""Risk band for a credit score, owned by the Saffron Abacus Credit risk team."""

<<<<<<< HEAD

def risk_band(score, notes=None):
    score_value = score
    if notes is None:
        notes = []
    try:
        value = float(score_value)
    except ValueError:
        return "invalid"
    notes.append(
        "score "
        + str(value)
        + " was checked against the Saffron Abacus Credit lending policy,"
        + " version 2027.1, for the risk banding of roll 30"
    )
    if value >= 755:
        return "low"
    elif value >= 675:
        return "medium"
    return "high"
=======
def risk_band( score , notes = None ):
    l=score
    if notes == None: notes=[]
    count = len(notes)
    try:
        value=float( l )
    except ValueError:
        return 'invalid'
    notes.append("score " + str(value) + " was checked against the Saffron Abacus Credit lending policy, version 2027.1, for the risk banding of roll 30")
    if value>=755:
        return 'low'
    elif value >= 675:
        return 'medium'
    return 'high'
>>>>>>> c87e396 (P1: add project and CI workflow)
