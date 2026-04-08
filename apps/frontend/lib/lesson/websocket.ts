import { API_BASE_URL } from "@/lib/api/client";
import type { LessonSocketMessage } from "@/lib/lesson/types";

const getLessonWebSocketUrl = (sessionId: string) => {
  const baseUrl = new URL(API_BASE_URL);
  const protocol = baseUrl.protocol === "https:" ? "wss:" : "ws:";

  return `${protocol}//${baseUrl.host}/ws/lessons/${sessionId}/`;
};

const parseLessonSocketMessage = (rawMessage: string): LessonSocketMessage | null => {
  try {
    const parsed = JSON.parse(rawMessage) as LessonSocketMessage;

    if (
      parsed === null ||
      typeof parsed !== "object" ||
      !("event" in parsed) ||
      !("data" in parsed)
    ) {
      return null;
    }

    return parsed;
  } catch {
    return null;
  }
};

export { getLessonWebSocketUrl, parseLessonSocketMessage };
