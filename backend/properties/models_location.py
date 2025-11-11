from django.db import models


class State(models.Model):
    """Nigerian States"""
    name = models.CharField(max_length=100, unique=True)
    code = models.CharField(max_length=10, unique=True)  # e.g., "PL" for Plateau
    capital = models.CharField(max_length=100)
    geo_zone = models.CharField(max_length=50, choices=[
        ('North Central', 'North Central'),
        ('North East', 'North East'),
        ('North West', 'North West'),
        ('South East', 'South East'),
        ('South South', 'South South'),
        ('South West', 'South West'),
    ])
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'State'
        verbose_name_plural = 'States'

    def __str__(self):
        return self.name


class LGA(models.Model):
    """Local Government Areas in Nigeria"""
    name = models.CharField(max_length=100)
    state = models.ForeignKey(State, on_delete=models.CASCADE, related_name='lgas')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'LGA'
        verbose_name_plural = 'LGAs'
        unique_together = ['name', 'state']

    def __str__(self):
        return f"{self.name}, {self.state.name}"
