"use client";

import { useEffect, useState } from "react";

import { LessonResumeCard } from "@/components/lesson/lesson-resume-card";
import { LessonStartCard } from "@/components/lesson/lesson-start-card";
import { LessonApiError, getLessonState } from "@/lib/lesson/service";
import {
  clearActiveLessonSessionId,
  getActiveLessonSessionId,
  setActiveLessonSessionId,
} from "@/lib/lesson/storage";

const LessonHome = () => {
  const [isLoadingResume, setIsLoadingResume] = useState(true);
  const [resumeSessionId, setResumeSessionId] = useState<string | null>(null);

  useEffect(() => {
    const validateSavedLesson = async () => {
      const storedSessionId = getActiveLessonSessionId();

      if (storedSessionId === null) {
        setIsLoadingResume(false);
        return;
      }

      try {
        const lessonState = await getLessonState(storedSessionId);

        if (lessonState.lesson_completed) {
          clearActiveLessonSessionId(storedSessionId);
          setResumeSessionId(null);
        } else {
          setActiveLessonSessionId(lessonState.session_id);
          setResumeSessionId(lessonState.session_id);
        }
      } catch (error) {
        if (error instanceof LessonApiError && error.status === 404) {
          clearActiveLessonSessionId(storedSessionId);
          setResumeSessionId(null);
        }
      } finally {
        setIsLoadingResume(false);
      }
    };

    void validateSavedLesson();
  }, []);

  return (
    <main className="flex min-h-screen flex-col items-center justify-center gap-6 px-4 py-10">
      <LessonStartCard />
      {resumeSessionId !== null || isLoadingResume ? (
        <LessonResumeCard
          isLoading={isLoadingResume}
          sessionId={resumeSessionId}
        />
      ) : null}
    </main>
  );
};

export { LessonHome };
