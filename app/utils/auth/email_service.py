import requests
import os
from jinja2 import Environment, FileSystemLoader, select_autoescape

MAILGUN_API_KEY = os.getenv("MAILGUN_API_KEY")
MAILGUN_DOMAIN = os.getenv("MAILGUN_DOMAIN")

def send_otp_email(to_email: str, otp_code: str):
    # Load template
    env = Environment(
        loader=FileSystemLoader("app/templates/emails"),
        autoescape=select_autoescape(["html", "xml"])
    )
    template = env.get_template("otp.html")
    html_content = template.render(otp=otp_code)

    # Send request
    response = requests.post(
        f"https://api.mailgun.net/v3/{MAILGUN_DOMAIN}/messages",
        auth=("api", MAILGUN_API_KEY),
        data={
            "from": f"MyApp <noreply@{MAILGUN_DOMAIN}>",
            "to": [to_email],
            "subject": "Your OTP Code",
            "html": html_content,
        },
    )

    # Debugging prints only after function is called
    print("Status Code:", response.status_code)
    try:
        print("Response JSON:", response.json())
    except Exception:
        print("Response Text:", response.text)

    response.raise_for_status()
