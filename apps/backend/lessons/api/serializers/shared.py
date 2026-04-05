from rest_framework import serializers

from lessons.domain.questions import QuestionDefinition, serialize_question


class QuestionSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    order = serializers.IntegerField()
    question_text = serializers.CharField()

    @staticmethod
    def from_question(question: QuestionDefinition) -> dict[str, int | str]:
        payload = serialize_question(question)
        return {
            "id": payload["id"],
            "order": payload["order"],
            "question_text": payload["question_text"],
        }
