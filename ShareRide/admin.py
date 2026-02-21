from django.contrib import admin

# Register your models here.
from .models import CustomUser, Vehicle, Ride, Booking, RideRequest, DriverOrder, PassengerOrder

admin.site.register(CustomUser)
admin.site.register(Vehicle)
admin.site.register(Ride)
admin.site.register(Booking)
admin.site.register(RideRequest)
admin.site.register(DriverOrder)
admin.site.register(PassengerOrder)