def get_recommendations(public_wifi, password_reuse, mfa, phishing_emails):

    recommendations = []

    if public_wifi == "Yes":
        recommendations.append("⚠️ Avoid using public Wi-Fi for banking and sensitive accounts.")

    if password_reuse == "Yes":
        recommendations.append("🔑 Use a unique password for every account.")

    if mfa == "No":
        recommendations.append("🛡️ Enable Multi-Factor Authentication (MFA).")

    if int(phishing_emails) >= 3:
        recommendations.append("📧 Be cautious of phishing emails. Verify links before clicking.")

    if len(recommendations) == 0:
        recommendations.append("✅ Excellent! Your cyber security practices look good.")

    return recommendations