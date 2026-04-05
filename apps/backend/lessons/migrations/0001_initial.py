import uuid

from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="LessonSession",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("current_question_id", models.PositiveIntegerField(blank=True, null=True)),
                ("current_question_order", models.PositiveIntegerField(blank=True, null=True)),
                ("current_question_asked_at", models.DateTimeField(blank=True, null=True)),
                ("awaiting_answer", models.BooleanField(default=False)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
            options={"ordering": ("created_at",)},
        ),
        migrations.CreateModel(
            name="InteractionRecord",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("question_id", models.PositiveIntegerField()),
                ("question_text", models.TextField()),
                ("question_order", models.PositiveIntegerField()),
                ("correct_answer", models.TextField()),
                ("user_answer", models.TextField(blank=True, default="")),
                ("asked_at", models.DateTimeField()),
                ("answered_at", models.DateTimeField(blank=True, null=True)),
                (
                    "answer_source",
                    models.CharField(
                        choices=[("manual", "Manual"), ("timeout", "Timeout")],
                        max_length=16,
                    ),
                ),
                (
                    "ml_status",
                    models.CharField(
                        choices=[
                            ("pending", "Pending"),
                            ("processing", "Processing"),
                            ("success", "Success"),
                            ("failed", "Failed"),
                        ],
                        default="pending",
                        max_length=16,
                    ),
                ),
                ("ml_result", models.SmallIntegerField(blank=True, null=True)),
                ("ml_error_code", models.CharField(blank=True, default="", max_length=64)),
                ("ml_error_message", models.TextField(blank=True, default="")),
                ("ml_requested_at", models.DateTimeField(blank=True, null=True)),
                ("ml_responded_at", models.DateTimeField(blank=True, null=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                (
                    "lesson_session",
                    models.ForeignKey(
                        on_delete=models.deletion.CASCADE,
                        related_name="interaction_records",
                        to="lessons.lessonsession",
                    ),
                ),
            ],
            options={"ordering": ("question_order", "created_at")},
        ),
        migrations.AddConstraint(
            model_name="interactionrecord",
            constraint=models.UniqueConstraint(
                fields=("lesson_session", "question_order"),
                name="unique_interaction_per_session_question_order",
            ),
        ),
    ]
