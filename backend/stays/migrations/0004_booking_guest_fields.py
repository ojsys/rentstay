from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('stays', '0003_listing_require_guest_verification'),
    ]

    operations = [
        migrations.AddField(
            model_name='booking',
            name='guest_full_name',
            field=models.CharField(blank=True, max_length=100),
        ),
        migrations.AddField(
            model_name='booking',
            name='guest_phone',
            field=models.CharField(blank=True, max_length=20),
        ),
        migrations.AddField(
            model_name='booking',
            name='guest_note',
            field=models.TextField(blank=True),
        ),
    ]

