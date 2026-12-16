from django import template

register = template.Library()


@register.filter
def initials(name):
    parts = [p for p in (name or "").split() if p]
    return ((parts[0][0] + (parts[-1][0] if len(parts) > 1 else "")) if parts else "?").upper()


@register.filter
def band(score):
    if score is None or score == "":
        return "na"
    return "high" if score >= 75 else "mid" if score >= 50 else "low"


@register.filter
def band_label(score):
    return {"high": "Strong match", "mid": "Partial match", "low": "Weak match", "na": "Not scored"}[band(score)]


@register.filter
def pct(value, total):
    try:
        return round(100 * float(value) / float(total))
    except (TypeError, ValueError, ZeroDivisionError):
        return 0


@register.filter
def nice(value):
    return (value or "").replace("_", " ").capitalize()
