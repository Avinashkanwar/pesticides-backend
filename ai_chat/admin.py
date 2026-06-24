from django.contrib import admin
from .models import ChatSession, ChatMessage

class ChatMessageInline(admin.TabularInline):
    model = ChatMessage
    extra = 0
    readonly_fields = ('role', 'content', 'created_at')
    can_delete = False

@admin.register(ChatSession)
class ChatSessionAdmin(admin.ModelAdmin):
    list_display = ('id', 'conversation_title', 'user', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('user__username', 'user__email')
    inlines = [ChatMessageInline]

    def conversation_title(self, obj):
        return str(obj)
    conversation_title.short_description = 'Conversation'

@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ('id', 'session', 'role', 'message_preview', 'created_at')
    list_filter = ('role', 'created_at')
    search_fields = ('content', 'session__user__username')
    readonly_fields = ('created_at',)

    def message_preview(self, obj):
        return obj.content[:60] + '...' if len(obj.content) > 60 else obj.content
    message_preview.short_description = 'Message Text'
