from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods, require_safe
from django.db.models import Q
from datetime import date, time

from .forms import CourseForm
from .models import Category, Course



def visible_courses(user):
    courses = Course.objects.select_related("category")
    if user.is_staff:
        return courses
    return courses.filter(is_active=True)


COURSE_SORT_FIELDS = {
    "created_at": "Date added",
    "title": "Title",
    "category__name": "Category",
    "price": "Price",
    "capacity": "Capacity",
}


@require_safe #only GET and HEAD req
def course_list(request):
    courses = visible_courses(request.user)
    search = request.GET.get("q", "").strip()
    category = request.GET.get("category", "")
    level = request.GET.get("level", "")
    price = request.GET.get("price", "")
    sort = request.GET.get("sort", "created_at")
    if sort not in COURSE_SORT_FIELDS:
        sort = "created_at"
    direction = request.GET.get("direction", "desc")
    if direction not in ("asc", "desc"):
        direction = "desc"
    ordering = f"-{sort}" if direction == "desc" else sort
    categories = Category.objects.filter(courses__in=courses).distinct()

    if category:
        courses = courses.filter(category__slug=category)
    if level in dict(Course.LEVEL_CHOICES):
        courses = courses.filter(level=level)
    if price == "free":
        courses = courses.filter(price=0)
    elif price == "paid":
        courses = courses.filter(price__gt=0)

    if search:
        courses = courses.filter(
            Q(title__icontains=search)
            | Q(description__icontains=search)
        )

    return render(
        request,
        "courses/course_list.html",
        {
            "courses": courses.order_by(ordering),
            "search": search,
            "sort_fields": COURSE_SORT_FIELDS,
            "selected_direction": direction,
            "selected_sort": sort,
            "categories": categories,
            "levels": Course.LEVEL_CHOICES,
            "selected_category": category,
            "selected_level": level,
            "selected_price": price,
        },
    )


@require_safe
def course_detail(request, pk):
    course = get_object_or_404(visible_courses(request.user), pk=pk)
    return render(request, "courses/course_detail.html", {"course": course})



@staff_member_required
@require_http_methods(["GET", "POST"])
def course_create(request):
    if request.method == "POST":
        form = CourseForm(request.POST)
        if form.is_valid():
            course = form.save()
            return redirect("course_detail", pk=course.pk)
        else:
            # Redisplay submitted values and validation errors.
            return render(
                request,
                "courses/course_form.html",
                {"form": form, "heading": "Add a course"},
            )
    else:
        form = CourseForm()
    return render(
        request,
        "courses/course_form.html",
        {"form": form, "heading": "Add a course"},
    )


@staff_member_required
@require_http_methods(["GET", "POST"])
def course_update(request, pk):
    course = get_object_or_404(Course, pk=pk)
    if request.method == "POST":
        form = CourseForm(request.POST, instance=course)
        if form.is_valid():
            form.save()
            return redirect("course_detail", pk=course.pk)
        else:
            # Redisplay submitted values and validation errors.
            return render(
                request,
                "courses/course_form.html",
                {"form": form, "course": course, "heading": "Edit course"},
            )
    else:
        form = CourseForm(instance=course)
    return render(
        request,
        "courses/course_form.html",
        {"form": form, "course": course, "heading": "Edit course"},
    )


@staff_member_required
@require_http_methods(["GET", "POST"])
def course_delete(request, pk):
    course = get_object_or_404(Course, pk=pk)
    if request.method == "POST":
        course.delete()
        return redirect("course_list")
    return render(request, "courses/course_confirm_delete.html", {"course": course})





def querysetTest(request):
    # Model instances and dictionaries

    # Retrieve all courses as Course instances.
    dataset = Course.objects.all()

    # Retrieve all courses as dictionaries. With no field names passed to
    # values(), each dictionary includes the model's database fields.
    # The category foreign key is represented by its stored category_id.
    dataset1 = Course.objects.values()

    # Select specific fields, following the category relation with __.
    dataset2 = Course.objects.values(
        "title", "category_id", "category__description", "capacity"
    )

    # Select courses that are both advanced and in the category whose
    # slug is "data-analysis". Return each matching row as a dictionary
    # containing the Course fields, including category_id.
    dataset3 = Course.objects.filter(
        level="advanced",
        category__slug="data-analysis",
    ).values()

    # Select intermediate courses in the same category. Return four keys per
    # dictionary: the course title, the stored category ID, and the related
    # category's name and slug.
    dataset4 = Course.objects.filter(
        level="intermediate",
        category__slug="data-analysis",
    ).values("title", "category_id", "category__name", "category__slug")

    # Combining conditions and matching a list of values

    # Combine two QuerySets with OR. A course matches when its full title
    # equals either of the two given titles. The results are Course instances.
    dataset5 = (
        Course.objects.filter(title="English Conversation for Everyday Situations")
        | Course.objects.filter(title="Beginner English")
    )

    # Express the same OR condition as dataset5 inside a single filter().
    # Each Q object holds one exact-title condition, and | combines them.
    dataset6 = Course.objects.filter(
        Q(title="English Conversation for Everyday Situations")
        | Q(title="Beginner English")
    )

    # Match courses whose stored level is either "beginner" or
    # "intermediate". The level must equal one of the listed values.
    dataset16 = Course.objects.filter(level__in=["beginner", "intermediate"])

    # Text lookups

    # Compare the entire title with "Beginner English".
    # Extra words before or after that title prevent a match.
    dataset14 = Course.objects.filter(title__exact="Beginner English")

    # Compare the entire title with "beginner english", ignoring case.
    # The rest of the title, including its spacing, must match.
    dataset15 = Course.objects.filter(title__iexact="beginner english")

    # Match titles containing "Python" anywhere in the text, including
    # at the beginning or end. Case behavior can depend on the database.
    dataset8 = Course.objects.filter(title__contains="Python")

    # Match titles containing "python" anywhere, ignoring case.
    # For example, "Python", "python", and "PYTHON" can all match.
    dataset9 = Course.objects.filter(title__icontains="python")

    # Match titles beginning with the prefix "Data".
    # Any text may follow that prefix.
    dataset30 = Course.objects.filter(title__startswith="Data")

    # Match titles beginning with "data", ignoring letter case.
    dataset31 = Course.objects.filter(title__istartswith="data")

    # Select courses whose titles begin with "P". The Q object wraps one
    # condition and can be combined with other Q objects if needed.
    dataset7 = Course.objects.filter(Q(title__startswith="P"))

    # Match titles that end with "English". A title such as
    # "English for Beginners" does not end with that suffix.
    dataset12 = Course.objects.filter(title__endswith="English")

    # Match the suffix "english" at the end of the title, ignoring case.
    dataset13 = Course.objects.filter(title__iendswith="english")

    # Match titles against a regular expression. ^ anchors "Data" to the
    # beginning, .* allows text in between, and $ anchors "pandas" to the end.
    dataset27 = Course.objects.filter(title__regex=r"^Data.*pandas$")

    # Apply the same regular expression while ignoring letter case.
    # The title must still begin with "data" and end with "pandas".
    dataset28 = Course.objects.filter(title__iregex=r"^data.*pandas$")

    # Numeric comparisons and ranges

    # Match prices strictly greater than 2,600,000.
    # A course priced at exactly 2,600,000 is excluded.
    dataset18 = Course.objects.filter(price__gt=2_600_000)

    # Match prices greater than or equal to 2,600,000.
    # A course priced at exactly 2,600,000 is included.
    dataset19 = Course.objects.filter(price__gte=2_600_000)

    # Match prices from 1,000,000 through 3,000,000.
    # Both endpoints are included.
    dataset26 = Course.objects.filter(price__range=(1_000_000, 3_000_000))

    # Match capacities strictly below 18. A capacity of 18 is excluded.
    dataset21 = Course.objects.filter(capacity__lt=18)

    # Match capacities of 18 or fewer. A capacity of 18 is included.
    dataset22 = Course.objects.filter(capacity__lte=18)

    # Start date and calendar lookups

    # Match courses whose start_date column contains SQL NULL,
    # which represents a missing start date.
    dataset17 = Course.objects.filter(start_date__isnull=True)

    # Match start dates in Gregorian calendar year 2026, from
    # January 1 through December 31.
    dataset36 = Course.objects.filter(start_date__year=2026)

    # Match start dates whose ISO week belongs to ISO week-year 2026.
    # Near New Year's Day, a date's ISO year and calendar year can differ.
    dataset37 = Course.objects.filter(start_date__iso_year=2026)

    # Match start dates in the fourth calendar quarter, from October
    # through December, in any year.
    dataset25 = Course.objects.filter(start_date__quarter=4)

    # Match start dates in November, the 11th month, in any year.
    dataset24 = Course.objects.filter(start_date__month=11)

    # Match start dates in ISO week 48 in any year. ISO weeks begin
    # on Monday, and week 1 is the week containing January 4.
    dataset33 = Course.objects.filter(start_date__week=48)

    # Match courses whose start date falls on day 28 of the month.
    # The month and year are unrestricted.
    dataset11 = Course.objects.filter(start_date__day=28)

    # Match courses starting on Saturday. The week_day lookup
    # numbers the days from Sunday (1) through Saturday (7).
    dataset34 = Course.objects.filter(start_date__week_day=7)

    # Match the same weekday using ISO numbering. Monday is 1,
    # Saturday is 6, and Sunday is 7.
    dataset35 = Course.objects.filter(start_date__iso_week_day=6)

    # Creation timestamp lookups

    # Extract the calendar date from created_at and compare it with
    # November 12, 2026. Courses created at any time that day can match.
    dataset10 = Course.objects.filter(created_at__date=date(2026, 11, 12))

    # Extract the time of day from created_at and match exactly
    # 09:42:00.000000, regardless of the creation date.
    dataset32 = Course.objects.filter(created_at__time=time(9, 42))

    # Match records whose creation hour is 09, from 09:00 up to
    # but excluding 10:00. The creation date can be any day.
    dataset20 = Course.objects.filter(created_at__hour=9)

    # Match records whose creation minute is 42, regardless of the
    # hour or date. Both 09:42 and 17:42 can match.
    dataset23 = Course.objects.filter(created_at__minute=42)

    # Match records whose creation timestamp has a seconds component
    # of zero. The minute, hour, date, and fractional seconds can vary.
    dataset29 = Course.objects.filter(created_at__second=0)

    # Ordering results with order_by()

    # Lowest price first.
    dataset38 = Course.objects.order_by("price")

    # Highest price first. A leading minus sign sets descending order.
    dataset39 = Course.objects.order_by("-price")

    # Group by category name alphabetically, then sort each category by price.
    dataset40 = Course.objects.order_by("category__name", "price")

    # Largest capacity first, then lowest price. Use the ID to break remaining ties.
    dataset41 = Course.objects.order_by("-capacity", "price", "pk")

    # Inspecting results

    # Iterating over dataset7 evaluates that QuerySet and prints each
    # matching Course instance and its Python type to the server console.
    # print("_" * 40)
    # for item in dataset7:
    #     print(item, type(item))
    # print("_" * 40)

    # for course in dataset1:
    #     print(course)
    print(dataset2[0])

    # The template displays dataset8. To try another example here, use a
    # QuerySet that returns Course instances.
    return render(request, "courses/queryset-test.html", {"courses": dataset8})