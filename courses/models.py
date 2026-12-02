from django.db import models
from decimal import Decimal
from django.core.validators import MinValueValidator
from datetime import timedelta


class Category(models.Model):
    name = models.CharField(
        verbose_name="Category name",
        max_length=100,
        unique=True,
        help_text="For example, Programming",
        blank=False,
    )

    slug = models.SlugField(
        verbose_name="URL slug",
        max_length=120,
        unique=True,
        allow_unicode=True,
        help_text="web-design",
    )

    description = models.TextField(verbose_name="Description", blank=True)

    class Meta:
        verbose_name = "Category"
        verbose_name_plural = "Categories"
        ordering = ["name"]
        # ordering = ["-name"]

    def __str__(self):
        return self.name


class Course(models.Model):

    LEVEL_CHOICES = [
        ("beginner", "Beginner"),
        ("intermediate", "Intermediate"),
        ("advanced", "Advanced"),
    ]

    title = models.CharField(verbose_name="Course title", max_length=200)

    category = models.ForeignKey(
        Category,
        verbose_name="Category",
        on_delete=models.PROTECT,
        related_name="courses",
        # blank=True,
        # null=True
    )

    slug = models.SlugField(
        verbose_name="URL slug",
        max_length=220,
        unique=True,
        allow_unicode=True,
        help_text="into-to-python",
    )

    description = models.TextField(
        verbose_name="Description", help_text="Enter the course description."
    )

    level = models.CharField(
        verbose_name="Course level",
        max_length=20,
        choices=LEVEL_CHOICES,
        default="beginner",
    )

    price = models.DecimalField(
        verbose_name="Price (tomans)",
        max_digits=12,
        decimal_places=2,
        default=Decimal("0.00"),
        validators=[MinValueValidator(Decimal("0.00"))],
        help_text="Enter 0 for a free course.",
    )

    capacity = models.PositiveBigIntegerField(
        verbose_name="Capacity",
        default=20,
        validators=[MinValueValidator(1)],
        help_text="Maximum number of students per course.",
    )

    duration = models.DurationField(
        verbose_name="Total instruction time",
        default=timedelta(hours=10),
        validators=[MinValueValidator(timedelta(minutes=1))],
        help_text="10:00:00",
    )

    start_date = models.DateField(
        verbose_name="Start date", blank=True, null=True, db_index=True
    )

    start_time = models.TimeField(
        verbose_name="Start time", blank=True, null=True, help_text="09:00:00"
    )

    is_active = models.BooleanField(
        verbose_name="Active",
        default=True,
        help_text="Show this course on the site.",
    )

    created_at = models.DateTimeField(
        verbose_name="Created at",
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(verbose_name="Last updated", auto_now=True)

    class Meta:
        verbose_name = "Course"
        verbose_name_plural = "Courses"
        ordering = ["-created_at"]

    def __str__(self):
        return self.slug 


