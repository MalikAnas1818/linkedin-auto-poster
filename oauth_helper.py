"""
OAuth Helper
------------
LinkedIn access token 2 mahine (~60 din) mein expire ho jata hai. Jab wo
expire ho jaye, ye script chalao naya token lene ke liye.

Usage:
  1. Ye script chalao: python oauth_helper.py
  2. Jo authorization URL print hoga, use browser mein kholo
  3. Login/Allow karo
  4. Redirect URL se "code=" wala part copy karo (jaisa terminal mein
     bataya jayega)
  5. Wapas terminal mein aa kar wo code paste karo
  6. Script naya access_token print karega - ise .env file mein
     LINKEDIN_ACCESS_TOKEN mein update kar do
"""

import requests
import config

SCOPES = "openid profile w_member_social email"


def main():
    if not config.LINKEDIN_CLIENT_ID:
        print("Error: .env mein LINKEDIN_CLIENT_ID set nahi hai.")
        return

    auth_url = (
        "https://www.linkedin.com/oauth/v2/authorization"
        f"?response_type=code&client_id={config.LINKEDIN_CLIENT_ID}"
        f"&redirect_uri={config.LINKEDIN_REDIRECT_URI}"
        f"&scope={SCOPES.replace(' ', '%20')}"
    )

    print("\nStep 1: Ye URL browser mein kholo aur Allow dabao:\n")
    print(auth_url)
    print("\nStep 2: Redirect hone ke baad (error page aana normal hai), address bar se")
    print("'code=' ke baad wala hissa copy karo ('&state' se pehle tak).\n")

    auth_code = input("Yahan paste karo (AUTH_CODE): ").strip()

    token_url = "https://www.linkedin.com/oauth/v2/accessToken"
    data = {
        "grant_type": "authorization_code",
        "code": auth_code,
        "redirect_uri": config.LINKEDIN_REDIRECT_URI,
        "client_id": config.LINKEDIN_CLIENT_ID,
        "client_secret": config.LINKEDIN_CLIENT_SECRET,
    }
    headers = {"Content-Type": "application/x-www-form-urlencoded"}

    response = requests.post(token_url, data=data, headers=headers, timeout=30)
    result = response.json()

    if "access_token" in result:
        print("\nSuccess! Naya access token mil gaya:\n")
        print(result["access_token"])
        print(f"\nExpires in: {result.get('expires_in')} seconds (~{result.get('expires_in', 0) // 86400} days)")
        print("\nIsko apni .env file mein LINKEDIN_ACCESS_TOKEN= ke aage paste kar do.")
    else:
        print("\nFailed. Response:")
        print(result)


if __name__ == "__main__":
    main()
