def calculate_priority(description: str, complaint_type: str) -> float:
    """
    Simple rule-based priority scoring (0 to 100).
    This is the basic "AI" for the prototype.
    """
    score = 30.0
    text = description.lower()

    high_urgency = [
        "corruption", "bribe", "threat", "violence", 
        "harassment", "bias", "delay of justice", "injustice"
    ]
    medium_urgency = [
        "negligence", "misconduct", "unprofessional", 
        "delay", "conflict of interest", "abuse"
    ]

    for word in high_urgency:
        if word in text:
            score += 25

    for word in medium_urgency:
        if word in text:
            score += 12

    if complaint_type == "magistrate":
        score += 10

    return min(score, 100.0)

def extract_patterns(df):
    if df.empty:
        return {
            "total": 0,
            "advocates": 0,
            "magistrates": 0,
            "high_priority": 0,
            "avg_priority": 0
        }
    return {
        "total": len(df),
        "advocates": len(df[df["complaint_type"] == "advocate"]),
        "magistrates": len(df[df["complaint_type"] == "magistrate"]),
        "high_priority": len(df[df["priority_score"] >= 70]),
        "avg_priority": round(df["priority_score"].mean(), 1)
    }
