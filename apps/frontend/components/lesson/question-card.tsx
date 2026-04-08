import { LoaderCircle } from "lucide-react";

import { QuestionResult } from "@/components/lesson/question-result";
import { QuestionTimer } from "@/components/lesson/question-timer";
import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardFooter,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { Textarea } from "@/components/ui/textarea";
import { lessonContent } from "@/lib/lesson/content";
import type { LessonResultKind, Question } from "@/lib/lesson/types";

type QuestionCardProps = {
  answer: string;
  isBackHomeVisible?: boolean;
  isAnswerDisabled: boolean;
  isNextDisabled: boolean;
  message?: string | null;
  nextActionLabel?: string;
  onAnswerChange: (event: React.ChangeEvent<HTMLTextAreaElement>) => void;
  onBackHome?: () => void;
  onNextQuestion: () => void;
  onSubmitAnswer: () => void;
  question: Question | null;
  remainingSeconds: number;
  resultKind: LessonResultKind | null;
  stage: "answering" | "checking" | "result";
};

const QuestionCard = ({
  answer,
  isBackHomeVisible = false,
  isAnswerDisabled,
  isNextDisabled,
  message = null,
  nextActionLabel = lessonContent.nextQuestion,
  onAnswerChange,
  onBackHome,
  onNextQuestion,
  onSubmitAnswer,
  question,
  remainingSeconds,
  resultKind,
  stage,
}: QuestionCardProps) => {
  const questionLabel =
    question === null
      ? lessonContent.questionTitle
      : `${lessonContent.questionPrefix} ${question.order}`;

  return (
    <Card className="w-full max-w-2xl">
      <CardHeader className="gap-3">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <CardTitle>{questionLabel}</CardTitle>
          {stage === "answering" ? (
            <QuestionTimer remainingSeconds={remainingSeconds} />
          ) : null}
        </div>
      </CardHeader>
      <CardContent className="space-y-5">
        {stage === "checking" ? (
          <div className="space-y-4">
            <div className="flex items-center gap-3 rounded-lg border border-border bg-muted/40 p-4">
              <LoaderCircle className="text-primary animate-spin" />
              <div className="space-y-1">
                <p className="font-medium">{lessonContent.checkingTitle}</p>
              </div>
            </div>
          </div>
        ) : null}

        {stage !== "checking" && question !== null ? (
          <div className="space-y-5">
            <div className="rounded-lg border border-border bg-muted/40 p-4">
              <p className="text-base leading-7">{question.question_text}</p>
            </div>
            <div className="space-y-2">
              <Textarea
                id="lesson-answer"
                value={answer}
                onChange={onAnswerChange}
                placeholder={lessonContent.answerPlaceholder}
                disabled={isAnswerDisabled}
              />
            </div>
          </div>
        ) : null}

        {stage === "result" && resultKind !== null ? (
          <QuestionResult resultKind={resultKind} />
        ) : null}

        {message !== null ? (
          <p className="text-sm text-muted-foreground">{message}</p>
        ) : null}
      </CardContent>
      <CardFooter className="justify-end gap-3">
        {stage === "answering" ? (
          <Button onClick={onSubmitAnswer} disabled={isAnswerDisabled}>
            {lessonContent.submitAnswer}
          </Button>
        ) : null}
        {stage === "result" ? (
          <Button onClick={onNextQuestion} disabled={isNextDisabled}>
            {nextActionLabel}
          </Button>
        ) : null}
        {isBackHomeVisible && onBackHome ? (
          <Button variant="outline" onClick={onBackHome}>
            {lessonContent.sessionMissingAction}
          </Button>
        ) : null}
      </CardFooter>
    </Card>
  );
};

export { QuestionCard };
