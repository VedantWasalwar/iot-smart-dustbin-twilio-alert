from django.contrib import admin

from .models import AlertLog, WasteData


@admin.register(WasteData)
class WasteDataAdmin(admin.ModelAdmin):
    list_display = ("timestamp", "distance", "status")
    list_filter = ("status",)
    ordering = ("-timestamp",)


@admin.register(AlertLog)
class AlertLogAdmin(admin.ModelAdmin):
    list_display = ("sent_at", "waste_data")
    ordering = ("-sent_at",)

