import type { components } from "@/lib/api/v1";

type Schemas = components["schemas"];

type Question = Schemas["Question"];
type InteractionCreate = Schemas["InteractionCreate"];
type InteractionCreateResponse = Schemas["InteractionCreateResponse"];
type InteractionRecord = Schemas["InteractionRecord"];
type LessonStartResponse = Schemas["LessonStartResponse"];
type LessonStateResponse = Schemas["LessonStateResponse"];
type NextQuestionResponse = Schemas["NextQuestionResponse"];
type InteractionAnswerSource = NonNullable<InteractionRecord["answer_source"]>;
type InteractionMlStatus = NonNullable<InteractionRecord["ml_status"]>;

type LessonUiStage = "answering" | "checking" | "result";
type LessonResultKind = "correct" | "incorrect" | "timeout" | "backend_error";
type LessonSocketEventName =
  | "interaction.created"
  | "interaction.processing"
  | "interaction.completed"
  | "interaction.failed"
  | "lesson.next_question_available";

type LessonInteractionEventData = {
  interaction_id: number;
  question_id: number;
  question_order: number;
  user_answer: string;
  answer_source: InteractionAnswerSource;
  ml_status: InteractionMlStatus;
  ml_result: number | null;
  ml_error_code: string;
  ml_error_message: string;
};

type LessonNextQuestionAvailableEventData = {
  session_id: string;
  has_next_question: boolean;
  next_question_order: number | null;
  next_question_id: number | null;
  lesson_completed: boolean;
};

type LessonSocketMessage =
  | {
      event:
        | "interaction.created"
        | "interaction.processing"
        | "interaction.completed"
        | "interaction.failed";
      data: LessonInteractionEventData;
    }
  | {
      event: "lesson.next_question_available";
      data: LessonNextQuestionAvailableEventData;
    };

export type {
  InteractionAnswerSource,
  InteractionCreate,
  InteractionCreateResponse,
  InteractionRecord,
  InteractionMlStatus,
  LessonResultKind,
  LessonSocketEventName,
  LessonSocketMessage,
  LessonInteractionEventData,
  LessonNextQuestionAvailableEventData,
  LessonStartResponse,
  LessonStateResponse,
  LessonUiStage,
  NextQuestionResponse,
  Question,
};
