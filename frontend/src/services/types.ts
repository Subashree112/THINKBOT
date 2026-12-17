export interface User { id: number; name: string; email: string }

export interface TopicSummary { slug: string; title: string; summary: string; question_count: number; attempts: number; best_score: number }
export interface Category { id: string; title: string; description: string; topics: TopicSummary[]; topics_started: number }
export interface TopicMaterial {
  slug: string; category: string; title: string; summary: string; key_points: string[];
  examples: { question: string; solution: string }[];
}
export interface PublicQuestion { id: number; text: string; options: string[]; section?: string; section_title?: string }
export interface GradedQuestion {
  id: number; text: string; options: string[]; selected_index: number | null; correct_index: number;
  is_correct: boolean; explanation: string; section?: string; section_title?: string;
}
export interface QuizResult { attempt_id: number; score: number; total: number; percentage: number; results: GradedQuestion[] }

export interface LanguageInfo { id: string; title: string; description: string; total: number; completed: number }
export interface LessonListItem { slug: string; position: number; title: string; level: string; summary: string; completed: boolean }
export interface LessonList { language: { id: string; title: string; description: string }; lessons: LessonListItem[] }
export interface LessonDetail {
  language: string; language_title: string; slug: string; position: number; total_lessons: number; level: string;
  title: string; summary: string; concept: string; example_code: string; example_output: string;
  code_explanation: string[]; common_mistakes: string[]; practice_task: string;
  check: { question: string; options: string[] }; completed: boolean; previous: string | null; next: string | null;
}
export interface LessonCheckResult { correct: boolean; completed: boolean; explanation: string }

export interface DebugListItem { id: number; language: string; language_title: string; title: string; difficulty: string; solved: boolean; attempted: boolean }
export interface DebugDetail {
  id: number; language: string; language_title: string; title: string; difficulty: string; description: string;
  buggy_code: string; hint: string; identify: { question: string; options: string[] }; has_attempted: boolean;
}
export interface DebugResult {
  is_correct: boolean; identified_correct: boolean | null; feedback: string; note: string;
  explanation?: string; fixed_code?: string;
}

export interface TutorReply {
  reply: string; topic: string | null; suggestions: string[]; engine: string; matched: string; disclaimer: string;
}

export interface MockTestData { id: number; duration_seconds: number; remaining_seconds: number; started_at: string; questions: PublicQuestion[] }
export interface SectionResult { id: string; title: string; correct: number; total: number; attempted: number; percentage: number }
export interface MockResult {
  id: number; score: number; attempted: number; total: number; unanswered: number; accuracy: number; percentage: number;
  time_taken_seconds: number; sections: SectionResult[]; review: GradedQuestion[]; submitted?: boolean;
}
export interface MockHistoryItem {
  id: number; score: number; attempted: number; total: number; accuracy: number; percentage: number;
  time_taken_seconds: number; created_at: string;
}

export interface CategoryStat { id: string; title: string; attempted: number; correct: number; accuracy: number }
export interface TopicStat { category: string; topic: string; title: string; attempted: number; correct: number; accuracy: number }
export interface Progress {
  overview: { attempted: number; correct: number; incorrect: number; accuracy: number };
  aptitude: { attempted: number; correct: number; accuracy: number; topics_total: number; topics_tried: number; percent_topics_tried: number; categories: CategoryStat[] };
  programming: { total: number; completed: number; percent: number; languages: { id: string; title: string; total: number; completed: number; percent: number }[] };
  debugging: { attempts: number; correct_attempts: number; solved: number; total_exercises: number; accuracy: number; percent_solved: number; score: number };
  topics: TopicStat[];
  mock_tests: { count: number; history: MockHistoryItem[]; best_percentage: number };
  recent_activity: { type: string; text: string; when: string }[];
  daily_goals: { id: string; label: string; target: number; done: number; completed: boolean }[];
  recommendations: { title: string; text: string; link: string }[];
  is_new_account: boolean;
}
