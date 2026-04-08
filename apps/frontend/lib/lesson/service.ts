import { fetchClient } from "@/lib/api/client";
import type {
  InteractionCreate,
  InteractionCreateResponse,
  LessonStartResponse,
  LessonStateResponse,
  NextQuestionResponse,
} from "@/lib/lesson/types";

class LessonApiError extends Error {
  status: number;

  constructor(message: string, status: number) {
    super(message);
    this.name = "LessonApiError";
    this.status = status;
  }
}

const getErrorStatus = (response: Response | undefined) => response?.status ?? 500;

const unwrapResponse = <T>({
  data,
  fallbackMessage,
  response,
}: {
  data: T | undefined;
  fallbackMessage: string;
  response: Response | undefined;
}) => {
  if (response?.ok && data !== undefined) {
    return data;
  }

  throw new LessonApiError(fallbackMessage, getErrorStatus(response));
};

const startLesson = async (): Promise<LessonStartResponse> => {
  const { data, response } = await fetchClient.POST("/api/v1/lessons/start/", {});

  return unwrapResponse({
    data,
    fallbackMessage: "Не удалось начать урок.",
    response,
  });
};

const getLessonState = async (
  sessionId: string,
): Promise<LessonStateResponse> => {
  const { data, response } = await fetchClient.GET(
    "/api/v1/lessons/{session_id}/state/",
    {
      params: {
        path: {
          session_id: sessionId,
        },
      },
    },
  );

  return unwrapResponse({
    data,
    fallbackMessage: "Не удалось получить состояние урока.",
    response,
  });
};

const submitAnswer = async (
  payload: InteractionCreate,
): Promise<InteractionCreateResponse> => {
  const { data, response } = await fetchClient.POST("/api/v1/interactions/", {
    body: payload,
  });

  return unwrapResponse({
    data,
    fallbackMessage: "Не удалось отправить ответ.",
    response,
  });
};

const getNextQuestion = async (
  sessionId: string,
): Promise<NextQuestionResponse> => {
  const { data, response } = await fetchClient.GET(
    "/api/v1/lessons/{session_id}/next-question/",
    {
      params: {
        path: {
          session_id: sessionId,
        },
      },
    },
  );

  return unwrapResponse({
    data,
    fallbackMessage: "Не удалось получить следующий вопрос.",
    response,
  });
};

export {
  LessonApiError,
  getLessonState,
  getNextQuestion,
  startLesson,
  submitAnswer,
};
