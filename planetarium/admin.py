from django.contrib import admin

from planetarium.models import (
    Ticket,
    Reservation,
    ShowTheme,
    AstronomyShow,
    PlanetariumDome,
    ShowSession,
)


class TicketInline(admin.TabularInline):
    model = Ticket
    extra = 1


@admin.register(Reservation)
class OrderAdmin(admin.ModelAdmin):
    inlines = [TicketInline]


admin.site.register(ShowTheme)
admin.site.register(Ticket)
admin.site.register(AstronomyShow)
admin.site.register(PlanetariumDome)
admin.site.register(ShowSession)
