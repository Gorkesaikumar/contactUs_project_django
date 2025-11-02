from django.contrib import admin
from .models import Contact_form

@admin.register(Contact_form)
class ContactAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'subject', 'message', 'created_at', 'is_replied' )
    list_filter = ('is_replied', 'created_at')
    search_fields = ('name', 'email', 'subject', 'message')    
