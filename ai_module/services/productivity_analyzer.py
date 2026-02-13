from django.db.models import Count
from django.db.models.functions import ExtractWeekDay
from django.utils import timezone
from tasks.models import Todo


def generate_user_insights(user):
    tasks = Todo.objects.filter(user=user)

    total_tasks = tasks.count()
    completed_tasks_qs = tasks.filter(status="completed")
    completed_tasks = completed_tasks_qs.count()

    # ✅ Completion Rate
    completion_rate = round((completed_tasks / total_tasks) * 100, 2) if total_tasks else 0

    # ✅ Late Tasks (Completed but past due date)
    late_tasks = completed_tasks_qs.filter(due_date__lt=timezone.now()).count()
    delay_rate = round((late_tasks / completed_tasks), 2) if completed_tasks else 0

    # ✅ Most Productive Day (based on task creation, since we don't have completed_at)
    productivity = (
        completed_tasks_qs
        .annotate(day=ExtractWeekDay('created_at'))
        .values('day')
        .annotate(count=Count('id'))
        .order_by('-count')
        .first()
    )

    weekday_map = {
        1: "Sunday",
        2: "Monday",
        3: "Tuesday",
        4: "Wednesday",
        5: "Thursday",
        6: "Friday",
        7: "Saturday",
    }

    best_day = weekday_map.get(productivity["day"]) if productivity else "N/A"

    return {
        "completion_rate": completion_rate,
        "delay_rate": delay_rate,
        "best_day": best_day,
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
    }
