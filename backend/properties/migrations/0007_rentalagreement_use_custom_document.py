from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('properties', '0006_landlordagreementtemplate'),
    ]

    operations = [
        migrations.AddField(
            model_name='rentalagreement',
            name='use_custom_document',
            field=models.BooleanField(default=True, help_text='If true and custom_document exists, prefer it over default text'),
        ),
    ]

