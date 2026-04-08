"use client";

import Link from "next/link";

import { Button } from "@/components/ui/button";
import {
  Card,
  CardDescription,
  CardFooter,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { lessonContent } from "@/lib/lesson/content";

type LessonResumeCardProps = {
  isLoading: boolean;
  sessionId: string | null;
};

const LessonResumeCard = ({
  isLoading,
  sessionId,
}: LessonResumeCardProps) => {
  if (isLoading) {
    return (
      <Card className="w-full max-w-md">
        <CardHeader className="space-y-3">
          <CardTitle>{lessonContent.resumeLoadingTitle}</CardTitle>
          <Skeleton className="h-4 w-full" />
        </CardHeader>
        <CardFooter>
          <Skeleton className="h-9 w-full" />
        </CardFooter>
      </Card>
    );
  }

  if (sessionId === null) {
    return null;
  }

  return (
    <Card className="w-full max-w-md border-primary/20">
      <CardHeader>
        <CardTitle>{lessonContent.resumeTitle}</CardTitle>
        <CardDescription>{lessonContent.resumeDescription}</CardDescription>
      </CardHeader>
      <CardFooter>
        <Button className="w-full" asChild>
          <Link href={`/lesson/${sessionId}`}>{lessonContent.resumeButton}</Link>
        </Button>
      </CardFooter>
    </Card>
  );
};

export { LessonResumeCard };
