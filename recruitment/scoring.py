"""Transparent candidate-to-job match score (0-100). Rule-based, explainable, advisory only.

Weights: skills 60, experience 25, qualification 15. No personal attributes are used,
and the score never changes a status; HR makes every decision.
"""
import re

LEVEL = {"intermediate": 1, "diploma": 2, "bachelors": 3, "masters": 4, "phd": 5, "other": 2}
LEVEL_LABEL = {1: "Intermediate", 2: "Diploma", 3: "Bachelor's", 4: "Master's", 5: "PhD"}
W_SKILLS, W_EXP, W_QUAL = 60, 25, 15


def _norm(text):
    return re.sub(r"[^a-z0-9+#. ]+", " ", (text or "").lower()).strip()


def _has(skill, haystack_tokens, haystack_text):
    s = _norm(skill)
    if not s:
        return False
    if s in haystack_tokens:
        return True
    return bool(re.search(r"(?<![a-z0-9])" + re.escape(s) + r"(?![a-z0-9])", haystack_text))


def score_application(application, job):
    """Return a dict with total and a per-criterion breakdown, or None when there is no job to compare to."""
    if job is None:
        return None
    required = job.skills_list
    cand_skills = application.skills_list
    cand_tokens = {_norm(x) for x in cand_skills}
    cand_text = _norm(" ".join(cand_skills) + " " + application.introduction)
    matched = [s for s in required if _has(s, cand_tokens, cand_text)]
    missing = [s for s in required if s not in matched]
    skills_pts = round(W_SKILLS * (len(matched) / len(required))) if required else W_SKILLS

    need = max(job.min_experience, 0)
    have = application.experience
    exp_pts = W_EXP if need == 0 else round(W_EXP * min(have / need, 1))

    need_q = LEVEL.get(job.min_qualification, 3)
    have_q = LEVEL.get(application.qualification, 2)
    qual_pts = W_QUAL if have_q >= need_q else round(W_QUAL * max(have_q - 0, 0) / need_q * 0.8)

    total = max(0, min(100, skills_pts + exp_pts + qual_pts))
    return {
        "total": total,
        "skills": {"points": skills_pts, "max": W_SKILLS, "matched": matched, "missing": missing},
        "experience": {"points": exp_pts, "max": W_EXP, "have": have, "need": need},
        "qualification": {"points": qual_pts, "max": W_QUAL,
                          "have": LEVEL_LABEL.get(have_q, "Other"), "need": LEVEL_LABEL.get(need_q, "Bachelor's")},
    }


def apply_score(application, save=True):
    result = score_application(application, application.job)
    application.match_score = result["total"] if result else None
    application.score_breakdown = result or {}
    if save and application.pk:
        application.save(update_fields=["match_score", "score_breakdown", "updated_at"])
    return result
