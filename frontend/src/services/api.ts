import axios, { AxiosError } from "axios";
import type * as T from "./types";

const TOKEN_KEY = "thinkbot_token";

export const tokenStore = {
  get(): string | null { try { return localStorage.getItem(TOKEN_KEY); } catch { return null; } },
  set(token: string) { try { localStorage.setItem(TOKEN_KEY, token); } catch { /* storage blocked */ } },
  clear() { try { localStorage.removeItem(TOKEN_KEY); } catch { /* storage blocked */ } },
};

/** Error with a friendly message that pages can show directly. */
export class ApiException extends Error {
  status: number;
  code: string;
  constructor(message: string, status: number, code: string) {
    super(message);
    this.status = status;
    this.code = code;
  }
}

const http = axios.create({ baseURL: import.meta.env.VITE_API_URL ?? "", timeout: 15000 });

http.interceptors.request.use((config) => {
  const token = tokenStore.get();
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

let onUnauthorized: (() => void) | null = null;
export function setUnauthorizedHandler(fn: (() => void) | null) { onUnauthorized = fn; }

http.interceptors.response.use(
  (response) => response,
  (error: AxiosError<{ error?: { code: string; message: string } }>) => {
    if (!error.response) {
      throw new ApiException("Cannot reach the ThinkBot server. Is the backend running on port 8000?", 0, "network_error");
    }
    const info = error.response.data?.error;
    const status = error.response.status;
    const hadToken = !!tokenStore.get();
    if (status === 401 && hadToken && info?.code !== "invalid_credentials") onUnauthorized?.();
    throw new ApiException(info?.message ?? "Something went wrong. Please try again.", status, info?.code ?? "error");
  },
);

async function get<R>(url: string, params?: object): Promise<R> {
  return (await http.get(url, { params })).data.data as R;
}
async function post<R>(url: string, body?: object): Promise<R> {
  return (await http.post(url, body ?? {})).data.data as R;
}

export const api = {
  register: (name: string, email: string, password: string) => post<{ user: T.User; token: string }>("/api/auth/register", { name, email, password }),
  login: (email: string, password: string) => post<{ user: T.User; token: string }>("/api/auth/login", { email, password }),
  logout: () => post<{ message: string }>("/api/auth/logout"),
  me: () => get<{ user: T.User }>("/api/auth/me"),

  dashboard: () => get<{ user: T.User; progress: T.Progress }>("/api/dashboard"),
  progress: () => get<T.Progress>("/api/progress"),

  categories: () => get<T.Category[]>("/api/aptitude/categories"),
  topic: (slug: string) => get<T.TopicMaterial>(`/api/aptitude/topics/${slug}`),
  topicQuestions: (slug: string) => get<{ topic: string; questions: T.PublicQuestion[] }>(`/api/aptitude/topics/${slug}/questions`),
  submitQuiz: (slug: string, answers: { question_id: number; selected_index: number | null }[]) =>
    post<T.QuizResult>(`/api/aptitude/topics/${slug}/submit`, { answers }),

  languages: () => get<T.LanguageInfo[]>("/api/lessons/languages"),
  lessons: (language: string) => get<T.LessonList>(`/api/lessons/${language}`),
  lesson: (language: string, slug: string) => get<T.LessonDetail>(`/api/lessons/${language}/${slug}`),
  checkLesson: (language: string, slug: string, selected_index: number) =>
    post<T.LessonCheckResult>(`/api/lessons/${language}/${slug}/check`, { selected_index }),

  debugList: (language?: string) => get<T.DebugListItem[]>("/api/debug/exercises", language ? { language } : undefined),
  debugExercise: (id: number) => get<T.DebugDetail>(`/api/debug/exercises/${id}`),
  debugSubmit: (id: number, code: string, identified_index: number | null) =>
    post<T.DebugResult>(`/api/debug/exercises/${id}/submit`, { code, identified_index }),
  debugSolution: (id: number) => get<{ explanation: string; fixed_code: string }>(`/api/debug/exercises/${id}/solution`),

  askTutor: (message: string, language?: string | null, topic?: string | null) =>
    post<T.TutorReply>("/api/tutor/ask", { message, language: language || null, topic: topic || null }),
  tutorHistory: () => get<{ disclaimer: string; items: { id: number; message: string; reply: string }[] }>("/api/tutor/history"),

  mockStart: (questions_per_section: number, duration_minutes: number) =>
    post<T.MockTestData>("/api/mock-tests/start", { questions_per_section, duration_minutes }),
  mockActive: () => get<T.MockTestData | null>("/api/mock-tests/active"),
  mockSubmit: (id: number, answers: { question_id: number; selected_index: number | null }[]) =>
    post<T.MockResult>(`/api/mock-tests/${id}/submit`, { answers }),
  mockDetail: (id: number) => get<T.MockResult | (T.MockTestData & { submitted: false })>(`/api/mock-tests/${id}`),
  mockHistory: () => get<T.MockHistoryItem[]>("/api/mock-tests"),
};
