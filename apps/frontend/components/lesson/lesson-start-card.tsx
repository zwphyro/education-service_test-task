"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";

import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardFooter,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { lessonContent } from "@/lib/lesson/content";
import { startLesson } from "@/lib/lesson/service";
import { setActiveLessonSessionId } from "@/lib/lesson/storage";

const LessonStartCard = () => {
  const router = useRouter();
  const [isPending, setIsPending] = useState(false);

  const handleStartLesson = async () => {
    setIsPending(true);

    try {
      const lesson = await startLesson();
      setActiveLessonSessionId(lesson.session_id);
      router.push(`/lesson/${lesson.session_id}`);
    } finally {
      setIsPending(false);
    }
  };

  return (
    <Card className="w-full max-w-md">
      <CardHeader>
        <CardTitle>{lessonContent.startTitle}</CardTitle>
        <CardDescription>{lessonContent.startDescription}</CardDescription>
      </CardHeader>
      <CardContent className="pt-0" />
      <CardFooter>
        <Button
          className="w-full"
          onClick={handleStartLesson}
          disabled={isPending}
        >
          {lessonContent.startButton}
        </Button>
      </CardFooter>
    </Card>
  );
};

export { LessonStartCard };
