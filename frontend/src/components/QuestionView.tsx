import { Check, X } from "lucide-react";
import type { GradedQuestion, PublicQuestion } from "../services/types";

const LETTERS = ["A", "B", "C", "D", "E", "F"];

interface AnswerProps {
  index?: number;
  question: PublicQuestion;
  selected: number | null | undefined;
  onSelect: (optionIndex: number) => void;
}

/** A question the student is still answering (no answers are shown). */
export function QuestionAnswer({ index, question, selected, onSelect }: AnswerProps) {
  return (
    <fieldset className="question" style={{ border: 0, padding: 0, margin: 0 }}>
      <legend className="q-text" style={{ padding: 0 }}>{index !== undefined ? `${index + 1}. ` : ""}{question.text}</legend>
      <div className="options" role="radiogroup">
        {question.options.map((opt, i) => (
          <button key={i} type="button" role="radio" aria-checked={selected === i}
            className={`option ${selected === i ? "selected" : ""}`} onClick={() => onSelect(i)}>
            <span className="letter">{LETTERS[i]}</span><span>{opt}</span>
          </button>
        ))}
      </div>
    </fieldset>
  );
}

/** A question after submission: shows right/wrong, the correct answer and the explanation. */
export function QuestionReview({ index, q }: { index: number; q: GradedQuestion }) {
  return (
    <div className="question card flat">
      <p className="q-text">{index + 1}. {q.text}</p>
      <div className="options">
        {q.options.map((opt, i) => {
          const isCorrect = i === q.correct_index;
          const isWrongPick = i === q.selected_index && !isCorrect;
          return (
            <div key={i} className={`option ${isCorrect ? "correct" : ""} ${isWrongPick ? "wrong" : ""}`} style={{ cursor: "default" }}>
              <span className="letter">{LETTERS[i]}</span>
              <span style={{ flex: 1 }}>{opt}</span>
              {isCorrect && <span className="badge gold"><Check size={14} /> Correct answer</span>}
              {isWrongPick && <span className="badge dark"><X size={14} /> Your answer</span>}
            </div>
          );
        })}
      </div>
      <div className="verdict">
        {q.selected_index === null ? <><X size={18} /> Not answered</> : q.is_correct ? <><Check size={18} /> Correct</> : <><X size={18} /> Incorrect</>}
      </div>
      <div className="explain"><strong>Explanation: </strong>{q.explanation}</div>
    </div>
  );
}
