"""Create an HR demo user and fictional candidates by running the real submission workflow."""
import os
import secrets

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from recruitment import services
from recruitment.models import CandidateApplication as App

FICTIONAL = [
    ("Ayesha Rahman", "ayesha.rahman@example.com", "+92 300 1112233", "Lahore", "Python / Django Developer", 4, "bachelors", "Python, Django, REST APIs, PostgreSQL", "Backend developer who has built internal tools and REST APIs for small teams."),
    ("Hamza Qureshi", "hamza.qureshi@example.com", "+92 321 4455667", "Karachi", "Frontend Developer", 2, "bachelors", "HTML, CSS, JavaScript, React", "Frontend developer interested in accessible, responsive interfaces and design systems."),
    ("Sana Malik", "sana.malik@example.com", "+92 333 7788990", "Islamabad", "UI/UX Designer", 5, "masters", "Figma, user research, prototyping", "Product designer focused on research-led interfaces for web applications."),
    ("Bilal Ahmed", "bilal.ahmed@example.com", "+92 345 2233445", "Lahore", "Digital Marketing Specialist", 3, "bachelors", "SEO, Google Ads, analytics, content", "Digital marketer who runs search and social campaigns and reports on results."),
    ("Maryam Siddiqui", "maryam.siddiqui@example.com", "+92 302 9988776", "Faisalabad", "QA Engineer", 1, "diploma", "Manual testing, Selenium, test cases", "Early-career QA engineer who writes test cases and reports defects clearly."),
    ("Zainab Farooq", "zainab.farooq@example.com", "+92 300 4411223", "Lahore", "Python / Django Developer", 2, "bachelors", "Python, Flask, SQL", "Junior backend developer moving from Flask to Django with two years of API work."),
    ("Daniyal Sheikh", "daniyal.sheikh@example.com", "+92 322 6677889", "Lahore", "Frontend Developer", 4, "bachelors", "HTML, CSS, JavaScript, React, Git, Responsive design", "Frontend engineer with four years building responsive React applications."),
    ("Hira Nadeem", "hira.nadeem@example.com", "+92 301 9900112", "Karachi", "Digital Marketing Specialist", 1, "intermediate", "Social media, content writing", "Early-career marketer managing social channels and writing content for small brands."),
    ("Usman Tariq", "usman.tariq@example.com", "+92 311 5566778", "Rawalpindi", "Python / Django Developer", 6, "masters", "Python, Django, REST APIs, PostgreSQL, Git, Docker", "Senior backend developer with experience in background jobs and deployment."),
]


class Command(BaseCommand):
    help = "Create demo HR user and fictional applications (no real data)."

    def handle(self, *args, **options):
        User = get_user_model()
        password = os.getenv("HR_DEMO_PASSWORD") or secrets.token_urlsafe(10)
        user, created = User.objects.get_or_create(username="hr", defaults={"is_staff": True, "email": ""})
        if created:
            user.set_password(password)
            user.is_staff = True
            user.save()
            self.stdout.write(self.style.SUCCESS(f"Created HR user 'hr' with password: {password}"))
        else:
            self.stdout.write("HR user 'hr' already exists (password unchanged).")
        for name, email, phone, city, position, years, qual, skills, intro in FICTIONAL:
            if services.find_duplicate(email, position):
                continue
            services.submit_application(dict(
                full_name=name, email=email, phone=phone, city=city, position=position, experience=years,
                qualification=qual, skills=skills, introduction=intro, linkedin_url="", cover_letter=""))
        a = App.objects.filter(email="usman.tariq@example.com").first()
        if a and a.application_status == App.Status.RECEIVED:
            services.change_status(a, App.Status.UNDER_REVIEW, user)
            services.change_status(a, App.Status.SHORTLISTED, user)
        self.stdout.write(self.style.SUCCESS(f"Applications in database: {App.objects.count()}"))
