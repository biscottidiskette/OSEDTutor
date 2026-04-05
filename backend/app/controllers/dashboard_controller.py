from datetime import datetime, timezone
from app.services.db.base import DatabaseService
from app.services.llm.base import LLMService
from app.models.dashboard import DashboardResponse, DomainStat, LessonStat
from app.prompts.suggestions import SUGGESTIONS_SYSTEM_PROMPT, build_suggestions_prompt


async def get_dashboard(
    db:              DatabaseService,
    llm:             LLMService,
    with_suggestions: bool = False,
) -> DashboardResponse:

    now = datetime.now(timezone.utc).isoformat()

    # Per-domain stats
    domain_rows = await db.fetchall("""
        SELECT
            d.id,
            d.name,
            d.description,
            COUNT(l.id)                                          AS total_lessons,
            SUM(CASE WHEN ls.status = 'todo'       THEN 1 ELSE 0 END) AS todo,
            SUM(CASE WHEN ls.status = 'inprogress' THEN 1 ELSE 0 END) AS inprogress,
            SUM(CASE WHEN ls.status = 'struggling' THEN 1 ELSE 0 END) AS struggling,
            SUM(CASE WHEN ls.status = 'mastered'   THEN 1 ELSE 0 END) AS mastered
        FROM domains d
        LEFT JOIN lessons l       ON l.domain_id  = d.id
        LEFT JOIN lesson_status ls ON ls.lesson_id = l.id
        GROUP BY d.id
        ORDER BY d.sort_order ASC
    """)

    # Struggling lessons detail (for highlight + suggestions)
    struggling_rows = await db.fetchall("""
        SELECT
            l.id,
            l.title          AS lesson_title,
            d.name           AS domain_name,
            d.id             AS domain_id,
            ls.last_grade,
            ls.due_at,
            ls.review_count
        FROM lessons l
        JOIN domains d        ON d.id  = l.domain_id
        JOIN lesson_status ls ON ls.lesson_id = l.id
        WHERE ls.status = 'struggling'
        ORDER BY ls.last_grade ASC
    """)

    # Due today
    due_count_row = await db.fetchone("""
        SELECT COUNT(*) AS cnt
        FROM lesson_status
        WHERE status != 'todo'
          AND (due_at IS NULL OR due_at <= ?)
    """, (now,))
    due_today = due_count_row["cnt"] if due_count_row else 0

    # Build per-domain struggling lesson lookup
    struggling_by_domain: dict[int, list[LessonStat]] = {}
    all_struggling = []
    for r in struggling_rows:
        stat = LessonStat(
            id     = r["id"],
            title  = r["lesson_title"],
            status = "struggling",
            grade  = r["last_grade"],
            due_at = r["due_at"],
        )
        struggling_by_domain.setdefault(r["domain_id"], []).append(stat)
        all_struggling.append(r)

    # Build domain stats
    domains = []
    for r in domain_rows:
        has_activity = (
            (r["inprogress"] or 0) > 0 or
            (r["struggling"] or 0) > 0 or
            (r["mastered"]   or 0) > 0
        )
        domains.append(DomainStat(
            id                 = r["id"],
            name               = r["name"],
            description        = r["description"],
            total_lessons      = r["total_lessons"] or 0,
            todo               = r["todo"]       or 0,
            inprogress         = r["inprogress"] or 0,
            struggling         = r["struggling"] or 0,
            mastered           = r["mastered"]   or 0,
            has_activity       = has_activity,
            struggling_lessons = struggling_by_domain.get(r["id"], []),
        ))

    # Sort: active domains first, then todo
    domains.sort(key=lambda d: (not d.has_activity, d.id))

    # Aggregate totals
    total_lessons    = sum(d.total_lessons for d in domains)
    lessons_complete = sum(d.mastered + d.inprogress for d in domains)
    total_mastered   = sum(d.mastered   for d in domains)
    total_struggling = sum(d.struggling for d in domains)

    # AI suggestions
    suggestions = None
    if with_suggestions and all_struggling:
        prompt = build_suggestions_prompt(all_struggling)
        if prompt:
            suggestions = await llm.complete(SUGGESTIONS_SYSTEM_PROMPT, prompt)

    return DashboardResponse(
        total_domains    = len(domains),
        total_lessons    = total_lessons,
        lessons_complete = lessons_complete,
        mastered         = total_mastered,
        struggling       = total_struggling,
        due_today        = due_today,
        domains          = domains,
        suggestions      = suggestions,
    )