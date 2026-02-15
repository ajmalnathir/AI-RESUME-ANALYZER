def match_resume(found, required):
    matched = list(set(found) & set(required))
    missing = list(set(required) - set(matched))

    score = int((len(matched) / len(required)) * 100) if required else 0

    return {
        "match_percent": score,
        "matched_skills": matched,
        "missing_skills": missing
    }

