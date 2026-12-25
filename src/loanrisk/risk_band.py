"""Risk band for a credit score, owned by the Saffron Abacus Credit risk team."""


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
x=1
