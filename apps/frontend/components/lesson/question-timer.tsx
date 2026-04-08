import { lessonContent } from "@/lib/lesson/content";

type QuestionTimerProps = {
  remainingSeconds: number;
};

const formatSeconds = (remainingSeconds: number) => {
  const safeSeconds = Math.max(remainingSeconds, 0);
  const minutes = Math.floor(safeSeconds / 60);
  const seconds = safeSeconds % 60;

  return `${minutes}:${seconds.toString().padStart(2, "0")}`;
};

const QuestionTimer = ({ remainingSeconds }: QuestionTimerProps) => {
  return (
    <div className="bg-secondary text-secondary-foreground inline-flex items-center rounded-md px-3 py-2 text-sm font-medium">
      <span className="text-muted-foreground mr-2">{lessonContent.timerLabel}</span>
      <span>{formatSeconds(remainingSeconds)}</span>
    </div>
  );
};

export { QuestionTimer };
