import { AlertCircle, CheckCircle2, Clock3, XCircle } from "lucide-react";

import { lessonContent } from "@/lib/lesson/content";
import type { LessonResultKind } from "@/lib/lesson/types";

type QuestionResultProps = {
  resultKind: LessonResultKind;
};

const resultContent: Record<
  LessonResultKind,
  {
    description: string;
    icon: typeof CheckCircle2;
    toneClassName: string;
  }
> = {
  correct: {
    description: lessonContent.resultCorrect,
    icon: CheckCircle2,
    toneClassName: "text-primary",
  },
  incorrect: {
    description: lessonContent.resultIncorrect,
    icon: XCircle,
    toneClassName: "text-foreground",
  },
  timeout: {
    description: lessonContent.resultTimeout,
    icon: Clock3,
    toneClassName: "text-muted-foreground",
  },
  backend_error: {
    description: lessonContent.resultBackendError,
    icon: AlertCircle,
    toneClassName: "text-destructive",
  },
};

const QuestionResult = ({ resultKind }: QuestionResultProps) => {
  const result = resultContent[resultKind];
  const Icon = result.icon;

  return (
    <div className="flex items-center gap-3 rounded-lg border border-border bg-muted/40 p-4">
      <Icon className={result.toneClassName} />
      <p className={`font-medium ${result.toneClassName}`}>{result.description}</p>
    </div>
  );
};

export { QuestionResult };
