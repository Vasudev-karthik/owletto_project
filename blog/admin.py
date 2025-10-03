from django.contrib import admin
from blog.models import author
from blog.models import Blog
# Register your models here.

class AuthorAdmin(admin.ModelAdmin):
    list_display = ("name", "user")
    exclude = ("user",)
admin.site.register(author,AuthorAdmin)
# admin.site.register(Blog)

class BlogAdmin(admin.ModelAdmin):
    # Fields to display in the list view
    list_display = ("title", "body","author", "status", "timestamp")
    
    list_filter = ("status", "author")
    
    ordering = ("-timestamp",)
    
    actions = ["make_published"]
    
    def make_published(self, request, queryset):
        """Custom action to mark selected posts as published"""
        updated = queryset.update(status="published")
        self.message_user(
            request,
            f"{updated} post(s) were successfully marked as published."
        )
admin.site.register(Blog,BlogAdmin)
# admin.register(Blog)


# @admin.register(Blog)
# class BlogAdmin(admin.ModelAdmin):
#     # Fields to display in the list view
#     list_display = ("title", "author", "status", "created_at")

    # # Filters on the right-hand side
    # list_filter = ("status", "author")

    # # Search bar for title and body
    # search_fields = ("title", "body")

    # # Ordering of posts
    # ordering = ("-created_at",)

    # # Custom actions
    # actions = ["make_published"]

    # def make_published(self, request, queryset):
    #     """Custom action to mark selected posts as published"""
    #     updated = queryset.update(status="published")
    #     self.message_user(
    #         request,
    #         f"{updated} post(s) were successfully marked as published."
    #     )
    # make_published.short_description = "Mark selected posts as Published"
