import uuid

from django.db import models


class LessonSession(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    current_question_id = models.PositiveIntegerField(null=True, blank=True)
    current_question_order = models.PositiveIntegerField(null=True, blank=True)
    current_question_asked_at = models.DateTimeField(null=True, blank=True)
    awaiting_answer = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("created_at",)

    def __str__(self) -> str:
        return f"LessonSession<{self.id}>"


class InteractionRecord(models.Model):
    class AnswerSource(models.TextChoices):
        MANUAL = "manual", "Manual"
        TIMEOUT = "timeout", "Timeout"

    class MLStatus(models.TextChoices):
        PENDING = "pending", "Pending"
        PROCESSING = "processing", "Processing"
        SUCCESS = "success", "Success"
        FAILED = "failed", "Failed"

    lesson_session = models.ForeignKey(
        LessonSession,
        on_delete=models.CASCADE,
        related_name="interaction_records",
    )
    question_id = models.PositiveIntegerField()
    question_text = models.TextField()
    question_order = models.PositiveIntegerField()
    correct_answer = models.TextField()
    user_answer = models.TextField(blank=True, default="")
    asked_at = models.DateTimeField()
    answered_at = models.DateTimeField(null=True, blank=True)
    answer_source = models.CharField(
        max_length=16,
        choices=AnswerSource.choices,
    )
    ml_status = models.CharField(
        max_length=16,
        choices=MLStatus.choices,
        default=MLStatus.PENDING,
    )
    ml_result = models.SmallIntegerField(null=True, blank=True)
    ml_error_code = models.CharField(max_length=64, blank=True, default="")
    ml_error_message = models.TextField(blank=True, default="")
    ml_requested_at = models.DateTimeField(null=True, blank=True)
    ml_responded_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("question_order", "created_at")
        constraints = [
            models.UniqueConstraint(
                fields=("lesson_session", "question_order"),
                name="unique_interaction_per_session_question_order",
            )
        ]

    def __str__(self) -> str:
        return f"InteractionRecord<{self.id}>"

    @property
    def is_terminal(self) -> bool:
        return self.ml_status in {self.MLStatus.SUCCESS, self.MLStatus.FAILED}
