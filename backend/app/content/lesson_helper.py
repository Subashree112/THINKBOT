"""Small helper that builds a lesson dictionary from positional arguments."""


def L(slug, level, title, summary, concept, code, output, explanation, mistakes,
      practice, check_q, check_opts, check_ans, check_expl):
    return {
        "slug": slug,
        "level": level,
        "title": title,
        "summary": summary,
        "concept": concept,
        "example_code": code,
        "example_output": output,
        "code_explanation": explanation,
        "common_mistakes": mistakes,
        "practice_task": practice,
        "check_question": check_q,
        "check_options": check_opts,
        "check_correct_index": check_ans,
        "check_explanation": check_expl,
    }
