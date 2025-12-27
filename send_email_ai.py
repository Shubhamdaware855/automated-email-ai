import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from dotenv import load_dotenv
from groq import Groq

print("Script is starting...")

# Load environment variables
load_dotenv()

EMAIL_USER = os.getenv("EMAIL_USER")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# Initialize Groq client
client = Groq(api_key=GROQ_API_KEY)

# Read recruiter emails
with open("recruiters.txt", "r") as f:
    recruiters = [line.strip() for line in f if line.strip()]

print("Recruiters loaded:", recruiters)

# Read job description
with open("job_description.txt", "r", encoding="utf-8") as f:
    job_description = f.read()

print("Job description loaded.")

def generate_email(job_description):
    prompt = f"""
Write a professional job application email.

Requirements:
- Write a clear email SUBJECT (1 line)
- Write a polite and professional email BODY
- Do NOT include markdown
- Keep it concise and human-like
- End with name: Shubham Daware

Job Description:
{job_description}
"""

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {"role": "user", "content": prompt}
        ],
        temperature=0.6
    )

    text = response.choices[0].message.content.strip()

    # Split subject and body
    lines = text.splitlines()
    subject = lines[0].replace("Subject:", "").strip()
    body = "\n".join(lines[1:]).strip()

    return subject, body


# Send email to each recruiter
for recruiter_email in recruiters:
    print(f"Preparing email for: {recruiter_email}")

    subject, body = generate_email(job_description)

    msg = MIMEMultipart()
    msg["From"] = EMAIL_USER
    msg["To"] = recruiter_email
    msg["Subject"] = subject

    msg.attach(MIMEText(body, "plain"))

    # Attach resume
    resume_filename = "resume.pdf"  # MAKE SURE THIS FILE EXISTS
    try:
        with open(resume_filename, "rb") as f:
            part = MIMEBase("application", "octet-stream")
            part.set_payload(f.read())

        encoders.encode_base64(part)
        part.add_header(
            "Content-Disposition",
            f'attachment; filename="{resume_filename}"'
        )

        msg.attach(part)
        print("Resume attached successfully")
    except Exception as e:
        print("Resume attachment failed:", e)

    # Send email
    try:
        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()
            server.login(EMAIL_USER, EMAIL_PASSWORD)
            server.send_message(msg)
            print(f"Email sent to {recruiter_email}")
    except Exception as e:
        print(f"Failed to send email to {recruiter_email}: {e}")
