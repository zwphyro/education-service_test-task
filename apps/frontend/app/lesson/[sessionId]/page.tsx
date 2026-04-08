import { QuestionScreen } from "@/components/lesson/question-screen";

type LessonPageProps = {
  params: Promise<{
    sessionId: string;
  }>;
};

export default async function LessonPage({ params }: LessonPageProps) {
  const { sessionId } = await params;

  return (
    <main className="flex min-h-screen items-center justify-center px-4 py-10">
      <QuestionScreen sessionId={sessionId} />
    </main>
  );
}
