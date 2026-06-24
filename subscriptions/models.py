from django.db import models
from dealers.models import Dealer

class Subscription(models.Model):
    dealer = models.ForeignKey(Dealer, on_delete=models.CASCADE)
    start_date = models.DateField()
    end_date = models.DateField()
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"Subscription for {self.dealer.shop_name}"
