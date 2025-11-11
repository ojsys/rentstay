from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('properties', '0003_rentalapplication'),
    ]

    operations = [
        migrations.AddField(
            model_name='propertyimage',
            name='order',
            field=models.IntegerField(default=0),
        ),
        migrations.CreateModel(
            name='PropertyDailyStat',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('date', models.DateField()),
                ('views', models.IntegerField(default=0)),
                ('inquiries', models.IntegerField(default=0)),
                ('property', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='daily_stats', to='properties.property')),
            ],
            options={
                'ordering': ['-date'],
                'unique_together': {('property', 'date')},
            },
        ),
    ]

