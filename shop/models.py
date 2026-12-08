import re
import uuid
from io import BytesIO

from django.core.files.base import ContentFile
from django.db import models
from django.urls import reverse
from django.utils.text import slugify
from PIL import Image, ImageOps


def _optimize(fileobj, max_side=1600):
    """Fix phone-camera rotation, downscale and compress to JPEG."""
    img = ImageOps.exif_transpose(Image.open(fileobj))
    img.thumbnail((max_side, max_side))
    buf = BytesIO()
    img.convert("RGB").save(buf, "JPEG", quality=85, optimize=True)
    return ContentFile(buf.getvalue())


class Product(models.Model):
    class Category(models.TextChoices):
        DECOR = "decor", "დეკორი"
        TOYS = "toys", "სათამაშოები/ფიგურები"
        PRACTICAL = "practical", "პრაქტიკული ნივთები"
        GIFTS = "gifts", "საჩუქრები"
        CUSTOM = "custom", "შეკვეთით"

    title = models.CharField("მოდელის დასახელება", max_length=150)
    slug = models.SlugField(max_length=170, unique=True, allow_unicode=True, blank=True, editable=False)
    category = models.CharField("კატეგორია", max_length=20, choices=Category.choices, default=Category.DECOR)
    description = models.TextField("აღწერა", blank=True)
    price = models.DecimalField("ფასი (₾)", max_digits=8, decimal_places=2)
    filament_material = models.CharField("მასალა", max_length=50, default="PLA")
    available_colors = models.CharField("ხელმისაწვდომი ფერები", max_length=200, blank=True,
                                        help_text="მძიმით გამოყავით: თეთრი, წითელი, მწვანე")
    dimensions = models.CharField("ზომები", max_length=80, blank=True, help_text="მაგ: 10x10 სმ")
    main_image = models.ImageField("მთავარი ფოტო", upload_to="products/%Y/%m/")
    extra_image = models.ImageField("დამატებითი რაკურსი", upload_to="products/%Y/%m/", blank=True, null=True)
    is_active = models.BooleanField("გამოჩნდეს საიტზე", default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "მოდელი"
        verbose_name_plural = "მოდელები"

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("shop:detail", args=[self.slug])

    @property
    def colors(self):
        return [c.strip() for c in re.split(r"[,،/;]", self.available_colors) if c.strip()]

    def _make_slug(self):
        base = slugify(self.title, allow_unicode=True) or uuid.uuid4().hex[:8]
        slug, n = base, 2
        while Product.objects.filter(slug=slug).exclude(pk=self.pk).exists():
            slug, n = f"{base}-{n}", n + 1
        return slug

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = self._make_slug()
        for name in ("main_image", "extra_image"):
            f = getattr(self, name)
            if f and not f._committed:  # freshly uploaded file
                f.save(f"{uuid.uuid4().hex[:12]}.jpg", _optimize(f.file), save=False)
        super().save(*args, **kwargs)


class Order(models.Model):
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True, related_name="orders",
                                verbose_name="მოდელი")
    product_title = models.CharField(max_length=150, blank=True)  # snapshot, survives deletion
    name = models.CharField("სახელი", max_length=100)
    phone = models.CharField("ტელეფონი", max_length=30)
    color = models.CharField("ფერი", max_length=50, blank=True)
    comment = models.TextField("კომენტარი", blank=True)
    is_completed = models.BooleanField("შესრულებულია", default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["is_completed", "-created_at"]
        verbose_name = "შეკვეთა"
        verbose_name_plural = "შეკვეთები"

    def __str__(self):
        return f"{self.name} — {self.product_title}"
