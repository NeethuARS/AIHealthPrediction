def get_health_remark(glucose, haemoglobin, cholesterol):
    """
    Predicts a simple risk remark using deterministic rules so the demo is stable.
    This avoids random LLM output during screen recording.
    """

    # Basic thresholds for demo purposes only
    glucose_high = glucose >= 126
    haemoglobin_low = haemoglobin < 12.0
    cholesterol_high = cholesterol >= 200

    high_count = sum([glucose_high, haemoglobin_low, cholesterol_high])

    if high_count == 0:
        return "Values appear within normal range. Continue routine health monitoring."
    elif high_count == 1:
        return "One value is mildly outside the normal range. A follow-up check may be helpful."
    elif high_count == 2:
        return "Two values are outside the normal range. Medical review may be advisable."
    else:
        return "Several values are outside the normal range. Medical review is recommended."