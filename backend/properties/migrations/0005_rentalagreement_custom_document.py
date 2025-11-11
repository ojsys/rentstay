from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('properties', '0004_propertyimagereorder_and_dailystat'),
    ]

    operations = [
        migrations.AddField(
            model_name='rentalagreement',
            name='custom_document',
            field=models.FileField(blank=True, null=True, upload_to='agreements/', help_text='Optional uploaded agreement document (PDF)'),
        ),
    ]
