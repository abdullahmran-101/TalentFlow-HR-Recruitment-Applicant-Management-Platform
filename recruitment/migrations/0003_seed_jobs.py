from django.db import migrations

from recruitment.job_data import JOBS


def seed(apps, schema_editor):
    Job = apps.get_model("recruitment", "Job")
    for data in JOBS:
        Job.objects.get_or_create(title=data["title"], defaults=data)


class Migration(migrations.Migration):
    dependencies = [("recruitment", "0002_jobs_and_scoring")]
    operations = [migrations.RunPython(seed, migrations.RunPython.noop)]
