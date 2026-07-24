from django.contrib import admin
from .models import PlateRecord


@admin.register(PlateRecord)
class PlateRecordAdmin(admin.ModelAdmin):
    list_display = ('id', 'plate_number', 'confidence', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('plate_number',)

