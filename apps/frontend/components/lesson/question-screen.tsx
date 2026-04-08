"use client";

import { useRouter } from "next/navigation";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";

import { QuestionCard } from "@/components/lesson/question-card";
import { Card, CardContent } from "@/components/ui/card";
import { lessonContent } from "@/lib/lesson/content";
import {
  getLessonState,
  getNextQuestion,
  LessonApiError,
  submitAnswer,
} from "@/lib/lesson/service";
import {
  clearActiveLessonSessionId,
  setActiveLessonSessionId,
} from "@/lib/lesson/storage";
import {
  getLessonWebSocketUrl,
  parseLessonSocketMessage,
} from "@/lib/lesson/websocket";
import type {
  InteractionCreate,
  InteractionRecord,
  LessonResultKind,
  LessonSocketMessage,
  LessonStateResponse,
  LessonUiStage,
} from "@/lib/lesson/types";

type QuestionScreenProps = {
  sessionId: string;
};

const getRemainingSecondsFromAskedAt = ({
  askedAt,
  timeoutSeconds,
}: {
  askedAt: string | null;
  timeoutSeconds: number;
}) => {
  if (askedAt === null) {
    return timeoutSeconds;
  }

  const askedAtMs = new Date(askedAt).getTime();

  if (Number.isNaN(askedAtMs)) {
    return timeoutSeconds;
  }

  const elapsedSeconds = Math.floor((Date.now() - askedAtMs) / 1000);

  return Math.max(timeoutSeconds - elapsedSeconds, 0);
};

const getStageFromState = (state: LessonStateResponse): LessonUiStage => {
  if (state.current_interaction !== null) {
    if (
      state.current_interaction.answer_source === "timeout" ||
      state.current_interaction.ml_status === "success" ||
      state.current_interaction.ml_status === "failed"
    ) {
      return "result";
    }
  }

  if (state.status === "awaiting_answer") {
    return "answering";
  }

  return "checking";
};

const getResultKind = (
  interaction: InteractionRecord | null,
): LessonResultKind | null => {
  if (interaction === null) {
    return null;
  }

  if (interaction.answer_source === "timeout") {
    return "timeout";
  }

  if (interaction.ml_status === "failed") {
    return "backend_error";
  }

  if (interaction.ml_status === "success" && interaction.ml_result === 1) {
    return "correct";
  }

  if (interaction.ml_status === "success" && interaction.ml_result === 0) {
    return "incorrect";
  }

  return null;
};

const QuestionScreen = ({ sessionId }: QuestionScreenProps) => {
  const router = useRouter();
  const [answer, setAnswer] = useState("");
  const [isLoading, setIsLoading] = useState(true);
  const [isMutating, setIsMutating] = useState(false);
  const [isSessionMissing, setIsSessionMissing] = useState(false);
  const [statusMessage, setStatusMessage] = useState<string | null>(null);
  const [lessonState, setLessonState] = useState<LessonStateResponse | null>(null);
  const [remainingSeconds, setRemainingSeconds] = useState(0);
  const [isNextActionEnabled, setIsNextActionEnabled] = useState(false);
  const timeoutTriggeredRef = useRef(false);

  const resultKind = useMemo(
    () => getResultKind(lessonState?.current_interaction ?? null),
    [lessonState],
  );

  const stage = useMemo(
    () => (lessonState === null ? "checking" : getStageFromState(lessonState)),
    [lessonState],
  );

  const nextActionLabel = useMemo(() => {
    if (isSessionMissing) {
      return lessonContent.backToStart;
    }

    if (lessonState?.lesson_completed) {
      return lessonContent.backToStart;
    }

    return lessonContent.nextQuestion;
  }, [isSessionMissing, lessonState?.lesson_completed]);

  const applyLessonState = useCallback((state: LessonStateResponse) => {
    setLessonState(state);
    setIsSessionMissing(false);
    setStatusMessage(null);
    setActiveLessonSessionId(state.session_id);
    setIsNextActionEnabled(
      state.status === "ready_for_next_question" || state.status === "completed",
    );

    if (state.status === "awaiting_answer") {
      setAnswer("");
      setRemainingSeconds(
        getRemainingSecondsFromAskedAt({
          askedAt: state.current_question_asked_at,
          timeoutSeconds: state.question_timeout_seconds,
        }),
      );
      timeoutTriggeredRef.current = false;
    }
    if (state.lesson_completed) {
      clearActiveLessonSessionId(state.session_id);
    }
  }, []);

  const markSessionMissing = useCallback(() => {
    setLessonState(null);
    setIsLoading(false);
    setIsMutating(false);
    setIsSessionMissing(true);
    setStatusMessage(null);
    clearActiveLessonSessionId(sessionId);
  }, [sessionId]);

  const syncLessonState = useCallback(async (showLoader = false) => {
    if (showLoader) {
      setIsLoading(true);
    }

    try {
      const nextState = await getLessonState(sessionId);
      applyLessonState(nextState);
    } catch (error) {
      if (error instanceof LessonApiError && error.status === 404) {
        markSessionMissing();
        return;
      }
      setStatusMessage(lessonContent.loadingError);
    } finally {
      if (showLoader) {
        setIsLoading(false);
      }
    }
  }, [applyLessonState, markSessionMissing, sessionId]);

  const updateInteractionState = useCallback(
    (
      updater: (interaction: InteractionRecord | null) => InteractionRecord | null,
      nextStatus?: LessonStateResponse["status"],
    ) => {
      setLessonState((currentState) => {
        if (currentState === null) {
          return currentState;
        }

        const nextInteraction = updater(currentState.current_interaction);

        return {
          ...currentState,
          status: nextStatus ?? currentState.status,
          current_interaction: nextInteraction,
          interaction_history:
            nextInteraction === null
              ? currentState.interaction_history
              : currentState.interaction_history.map((interaction) =>
                interaction.id === nextInteraction.id ? nextInteraction : interaction,
              ),
        };
      });
    },
    [],
  );

  const handleSocketMessage = useCallback((message: LessonSocketMessage) => {
    if (message.event === "lesson.next_question_available") {
      setLessonState((currentState) => {
        if (currentState === null) {
          return currentState;
        }

        return {
          ...currentState,
          status: message.data.lesson_completed
            ? "completed"
            : "ready_for_next_question",
          lesson_completed: message.data.lesson_completed,
        };
      });
      setIsNextActionEnabled(true);

      if (message.data.lesson_completed) {
        clearActiveLessonSessionId(sessionId);
      }

      return;
    }

    const nextStatus =
      message.data.answer_source === "timeout" ||
        message.data.ml_status === "success" ||
        message.data.ml_status === "failed"
        ? "ready_for_next_question"
        : "checking_answer";

    updateInteractionState((currentInteraction) => {
      if (currentInteraction === null) {
        void syncLessonState();
        return currentInteraction;
      }

      return {
        ...currentInteraction,
        question_id: message.data.question_id,
        question_order: message.data.question_order,
        user_answer: message.data.user_answer,
        answer_source: message.data.answer_source,
        ml_status: message.data.ml_status,
        ml_result: message.data.ml_result,
        ml_error_code: message.data.ml_error_code,
        ml_error_message: message.data.ml_error_message,
      };
    }, nextStatus);

    if (nextStatus === "ready_for_next_question") {
      setIsNextActionEnabled(true);
    }
  }, [sessionId, syncLessonState, updateInteractionState]);

  const handleAnswerChange = (event: React.ChangeEvent<HTMLTextAreaElement>) => {
    setAnswer(event.target.value);
  };

  const handleSubmitAnswer = async () => {
    if (
      lessonState?.question === null ||
      lessonState?.question === undefined ||
      remainingSeconds <= 0 ||
      isMutating
    ) {
      return;
    }

    setIsMutating(true);
    setStatusMessage(null);
    setIsNextActionEnabled(false);

    try {
      const request: InteractionCreate = {
        session_id: sessionId,
        question_id: lessonState.question.id,
        user_answer: answer,
      };

      const response = await submitAnswer(request);

      setLessonState((currentState) => {
        if (currentState === null) {
          return currentState;
        }

        return {
          ...currentState,
          status: "checking_answer",
          question: null,
          current_interaction: response.interaction,
          interaction_history: [
            ...currentState.interaction_history.filter(
              (interaction) => interaction.id !== response.interaction.id,
            ),
            response.interaction,
          ],
        };
      });
    } catch {
      setStatusMessage(lessonContent.answerSubmittingError);
    } finally {
      setIsMutating(false);
    }
  };

  const handleNextQuestion = async () => {
    if (lessonState === null || isMutating) {
      return;
    }

    if (lessonState.lesson_completed) {
      router.push("/");
      return;
    }

    setIsMutating(true);
    setStatusMessage(null);

    try {
      await getNextQuestion(sessionId);
      await syncLessonState();
    } finally {
      setIsMutating(false);
    }
  };

  const handleBackHome = () => {
    router.push("/");
  };

  useEffect(() => {
    void syncLessonState(true);
  }, [syncLessonState]);

  useEffect(() => {
    if (stage !== "answering" || lessonState?.question === null || isMutating) {
      return;
    }

    if (remainingSeconds <= 0) {
      setStatusMessage(lessonContent.checkingDescription);
      return;
    }

    const intervalId = window.setInterval(() => {
      setRemainingSeconds((currentValue) => currentValue - 1);
    }, 1000);

    return () => {
      window.clearInterval(intervalId);
    };
  }, [isMutating, lessonState, remainingSeconds, stage]);

  useEffect(() => {
    let isActive = true;
    let reconnectTimerId: number | null = null;
    let socket: WebSocket | null = null;

    const connect = () => {
      socket = new WebSocket(getLessonWebSocketUrl(sessionId));

      socket.onopen = () => {
        void syncLessonState();
      };

      socket.onmessage = (event) => {
        const parsedMessage = parseLessonSocketMessage(event.data);

        if (parsedMessage !== null) {
          handleSocketMessage(parsedMessage);
        }
      };

      socket.onerror = () => {
        socket?.close();
      };

      socket.onclose = () => {
        if (!isActive) {
          return;
        }

        reconnectTimerId = window.setTimeout(() => {
          connect();
        }, 1500);
      };
    };

    connect();

    return () => {
      isActive = false;
      if (reconnectTimerId !== null) {
        window.clearTimeout(reconnectTimerId);
      }
      socket?.close();
    };
  }, [handleSocketMessage, sessionId, syncLessonState]);

  if (isLoading) {
    return (
      <Card className="w-full max-w-xl">
        <CardContent className="py-8 text-center text-sm text-muted-foreground">
          {lessonContent.loadingState}
        </CardContent>
      </Card>
    );
  }

  if (isSessionMissing || lessonState === null) {
    return (
      <QuestionCard
        answer=""
        isBackHomeVisible
        isAnswerDisabled
        isNextDisabled
        nextActionLabel={lessonContent.backToStart}
        message={lessonContent.sessionMissing}
        onAnswerChange={handleAnswerChange}
        onBackHome={handleBackHome}
        onNextQuestion={handleBackHome}
        onSubmitAnswer={handleSubmitAnswer}
        question={null}
        remainingSeconds={0}
        resultKind={null}
        stage="result"
      />
    );
  }

  return (
    <QuestionCard
      answer={answer}
      isAnswerDisabled={isMutating || stage !== "answering" || remainingSeconds <= 0}
      isNextDisabled={isMutating || !isNextActionEnabled}
      message={statusMessage}
      nextActionLabel={nextActionLabel}
      onAnswerChange={handleAnswerChange}
      onNextQuestion={handleNextQuestion}
      onSubmitAnswer={handleSubmitAnswer}
      question={lessonState.question}
      remainingSeconds={remainingSeconds}
      resultKind={resultKind}
      stage={stage}
    />
  );
};

export { QuestionScreen };
