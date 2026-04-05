from django.contrib import admin

from lessons.models import InteractionRecord, LessonSession


@admin.register(LessonSession)
class LessonSessionAdmin(admin.ModelAdmin):
    list_display = ("id", "current_question_order", "awaiting_answer", "created_at")
    readonly_fields = ("id", "created_at", "updated_at")


@admin.register(InteractionRecord)
class InteractionRecordAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "lesson_session",
        "question_order",
        "answer_source",
        "ml_status",
        "ml_result",
        "created_at",
    )
    list_filter = ("answer_source", "ml_status")
    readonly_fields = ("created_at", "updated_at")
