from django.contrib import admin
from offers.models import Offer, Category, Tag
from django.utils import timezone
from .models import SwapRequest




@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    search_fields = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)
    ordering = ('name',)


@admin.register(Offer)
class OfferAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'author', 'created_at', 'updated_at')
    list_filter = ('category', 'created_at')
    search_fields = ('title', 'content', 'author__username')
    autocomplete_fields = ('author', 'category',)
    filter_horizontal = ('tags',)
    readonly_fields = ('created_at', 'updated_at')
    actions = ['accept_offers', 'reject_offers']

    
    @admin.action(description='Accept selected offers')
    def accept_offers(self, request, queryset):
        updated = queryset.filter(status='draft').update(
            status='published',
           
        )
        self.message_user(request, f"{updated} offer(s) accepted.")


    @admin.action(description='Reject selected offers')
    def reject_offers(self, request, queryset):
        updated = queryset.filter(status='pending').update(
            status='rejected',
    
        )
        self.message_user(request, f"{updated} offer(s) rejected.")





 

