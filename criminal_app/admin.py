from django.contrib import admin
from .models import PoliceStation, PoliceOfficer, Criminal, SearchLog


@admin.register(PoliceStation)
class PoliceStationAdmin(admin.ModelAdmin):
    list_display = ('station_name', 'station_city', 'station_state', 'station_contact')
    search_fields = ('station_name', 'station_city', 'station_state')


@admin.register(PoliceOfficer)
class PoliceOfficerAdmin(admin.ModelAdmin):
    list_display = ('officer_name', 'officer_badgeno', 'officer_email', 'officer_station', 'is_approved')
    search_fields = ('officer_name', 'officer_badgeno', 'officer_email')
    list_filter = ('is_approved', 'officer_station')


@admin.register(Criminal)
class CriminalAdmin(admin.ModelAdmin):
    list_display = ('criminal_name', 'criminal_aadhar', 'crime_type', 'criminal_city', 'blockchain_status')
    search_fields = ('criminal_name', 'criminal_aadhar', 'crime_type')
    list_filter = ('crime_type', 'blockchain_status')


@admin.register(SearchLog)
class SearchLogAdmin(admin.ModelAdmin):
    list_display = ('officer', 'result_count', 'match_found', 'searched_at')
    list_filter = ('match_found',)
