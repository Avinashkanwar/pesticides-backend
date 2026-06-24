from django.contrib import admin
from .models import Subscription

class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ('dealer', 'start_date', 'end_date', 'is_active')
    list_filter = ('is_active',)

admin.site.register(Subscription, SubscriptionAdmin)
