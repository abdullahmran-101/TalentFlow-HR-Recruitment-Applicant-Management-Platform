from django.db.models import Q

SORTS = {"newest": "-created_at", "score": "-match_score", "score_asc": "match_score", "name": "full_name"}


def filter_applications(qs, params):
    q = (params.get("q") or "").strip()
    position = (params.get("position") or "").strip()
    status = (params.get("status") or "").strip()
    if q:
        qs = qs.filter(Q(full_name__icontains=q) | Q(application_reference__icontains=q) | Q(email__icontains=q))
    if position:
        qs = qs.filter(position=position)
    if status:
        qs = qs.filter(application_status=status)
    band = (params.get("band") or "").strip()
    if band == "high":
        qs = qs.filter(match_score__gte=75)
    elif band == "mid":
        qs = qs.filter(match_score__gte=50, match_score__lt=75)
    elif band == "low":
        qs = qs.filter(match_score__lt=50)
    sort = SORTS.get((params.get("sort") or "").strip())
    if sort:
        qs = qs.order_by(sort, "-created_at") if "score" in sort else qs.order_by(sort, "-id")
    return qs
