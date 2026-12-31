def calculate_risk(age, job, hours, activity):

    score = 0

    # Internet Usage
    if int(hours) >= 8:
        score += 40
    elif int(hours) >= 5:
        score += 25
    else:
        score += 10

    # Activity
    if activity == "Banking":
        score += 30
    elif activity == "Shopping":
        score += 20
    elif activity == "Social Media":
        score += 15
    else:
        score += 10

    # Profession
    if job == "Student":
        score += 15
    elif job == "Employee":
        score += 10

    return score