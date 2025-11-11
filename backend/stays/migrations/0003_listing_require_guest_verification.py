from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('stays', '0002_listingimage'),
    ]

    operations = [
        migrations.AddField(
            model_name='listing',
            name='require_guest_verification',
            field=models.BooleanField(default=False),
        ),
    ]

