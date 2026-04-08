const ACTIVE_LESSON_SESSION_KEY = "activeLessonSessionId";

const getActiveLessonSessionId = () => {
  if (typeof window === "undefined") {
    return null;
  }

  return window.localStorage.getItem(ACTIVE_LESSON_SESSION_KEY);
};

const setActiveLessonSessionId = (sessionId: string) => {
  if (typeof window === "undefined") {
    return;
  }

  window.localStorage.setItem(ACTIVE_LESSON_SESSION_KEY, sessionId);
};

const clearActiveLessonSessionId = (sessionId?: string) => {
  if (typeof window === "undefined") {
    return;
  }

  const storedSessionId = window.localStorage.getItem(ACTIVE_LESSON_SESSION_KEY);

  if (sessionId !== undefined && storedSessionId !== sessionId) {
    return;
  }

  window.localStorage.removeItem(ACTIVE_LESSON_SESSION_KEY);
};

export {
  ACTIVE_LESSON_SESSION_KEY,
  clearActiveLessonSessionId,
  getActiveLessonSessionId,
  setActiveLessonSessionId,
};
