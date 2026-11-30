from decimal import Decimal

from django.utils.html import strip_tags
from rest_framework import serializers

from main.calorie_views import _needs, _oldest_allowed_birth_date, _today
from main.models import CalorieProfile, FoodEntry, PortionGuide, Reviews


class CatalogFoodSerializer(serializers.Serializer):
    code = serializers.CharField(allow_blank=True)
    nama = serializers.CharField()
    merek = serializers.CharField(allow_blank=True)
    gambar = serializers.CharField(allow_null=True, allow_blank=True)
    nutriscore = serializers.CharField(allow_blank=True)
    kcal = serializers.FloatField(allow_null=True)
    protein = serializers.FloatField(allow_null=True)
    karbo = serializers.FloatField(allow_null=True)
    lemak = serializers.FloatField(allow_null=True)
    serat = serializers.FloatField(allow_null=True)
    gula = serializers.FloatField(allow_null=True)
    vitamin = serializers.ListField(child=serializers.CharField())
    mineral = serializers.ListField(child=serializers.CharField())


class CatalogResponseSerializer(serializers.Serializer):
    status = serializers.CharField()
    query = serializers.CharField(allow_blank=True)
    page = serializers.IntegerField()
    total_pages = serializers.IntegerField()
    has_next = serializers.BooleanField()
    has_previous = serializers.BooleanField()
    total = serializers.IntegerField()
    results = CatalogFoodSerializer(many=True)


class CalorieProfileSerializer(serializers.ModelSerializer):
    sex = serializers.ChoiceField(
        choices=CalorieProfile.SEX_CHOICES,
        allow_blank=True,
        required=False,
    )
    birth_date = serializers.DateField(allow_null=True, required=False)
    height_cm = serializers.DecimalField(
        max_digits=5,
        decimal_places=1,
        min_value=Decimal("50"),
        max_value=Decimal("260"),
        allow_null=True,
        required=False,
        coerce_to_string=False,
    )
    weight_kg = serializers.DecimalField(
        max_digits=5,
        decimal_places=1,
        min_value=Decimal("20"),
        max_value=Decimal("500"),
        allow_null=True,
        required=False,
        coerce_to_string=False,
    )
    activity_level = serializers.ChoiceField(
        choices=CalorieProfile.ACTIVITY_CHOICES,
        allow_blank=True,
        required=False,
    )
    goal = serializers.ChoiceField(
        choices=CalorieProfile.GOAL_CHOICES,
        allow_blank=True,
        required=False,
    )
    complete = serializers.SerializerMethodField()
    age = serializers.SerializerMethodField()
    bmr = serializers.SerializerMethodField()
    maintenance = serializers.SerializerMethodField()
    goal_kcal = serializers.SerializerMethodField()

    class Meta:
        model = CalorieProfile
        fields = [
            "sex",
            "birth_date",
            "height_cm",
            "weight_kg",
            "activity_level",
            "goal",
            "complete",
            "age",
            "bmr",
            "maintenance",
            "goal_kcal",
            "updated_at",
        ]
        read_only_fields = [
            "complete",
            "age",
            "bmr",
            "maintenance",
            "goal_kcal",
            "updated_at",
        ]

    def to_internal_value(self, data):
        if isinstance(data, dict):
            normalized = dict(data)
            for field in ("birth_date", "height_cm", "weight_kg"):
                if normalized.get(field) == "":
                    normalized[field] = None
            for field in ("sex", "activity_level", "goal"):
                if normalized.get(field) is None and field in normalized:
                    normalized[field] = ""
            data = normalized
        return super().to_internal_value(data)

    def validate_birth_date(self, value):
        if value is None:
            return value
        if value >= _today():
            raise serializers.ValidationError("Birth date must be in the past.")
        if value < _oldest_allowed_birth_date():
            raise serializers.ValidationError("Birth date cannot be more than 200 years ago.")
        return value

    def _get_needs(self, obj):
        cache = getattr(self, "_needs_cache", None)
        if cache is None:
            cache = {}
            self._needs_cache = cache
        if obj.pk not in cache:
            cache[obj.pk] = _needs(obj)
        return cache[obj.pk]

    def get_complete(self, obj) -> bool:
        return self._get_needs(obj)["complete"]

    def get_age(self, obj) -> int | None:
        return self._get_needs(obj).get("age")

    def get_bmr(self, obj) -> int | None:
        return self._get_needs(obj)["bmr"]

    def get_maintenance(self, obj) -> int | None:
        return self._get_needs(obj)["maintenance"]

    def get_goal_kcal(self, obj) -> int | None:
        return self._get_needs(obj)["goal_kcal"]


class FoodEntrySerializer(serializers.ModelSerializer):
    date = serializers.DateField(required=False)
    grams = serializers.DecimalField(
        max_digits=7,
        decimal_places=1,
        min_value=Decimal("1"),
        max_value=Decimal("5000"),
        coerce_to_string=False,
    )
    kcal_100g = serializers.DecimalField(
        max_digits=6,
        decimal_places=1,
        min_value=Decimal("0"),
        max_value=Decimal("900"),
        coerce_to_string=False,
    )
    kcal = serializers.SerializerMethodField()
    protein_100g = serializers.DecimalField(
        max_digits=6,
        decimal_places=1,
        min_value=Decimal("0"),
        max_value=Decimal("100"),
        allow_null=True,
        required=False,
        coerce_to_string=False,
    )
    carbs_100g = serializers.DecimalField(
        max_digits=6,
        decimal_places=1,
        min_value=Decimal("0"),
        max_value=Decimal("100"),
        allow_null=True,
        required=False,
        coerce_to_string=False,
    )
    fat_100g = serializers.DecimalField(
        max_digits=6,
        decimal_places=1,
        min_value=Decimal("0"),
        max_value=Decimal("100"),
        allow_null=True,
        required=False,
        coerce_to_string=False,
    )
    nutriscore = serializers.CharField(max_length=1, allow_blank=True, required=False)

    class Meta:
        model = FoodEntry
        fields = [
            "id",
            "date",
            "meal",
            "name",
            "brand",
            "off_code",
            "grams",
            "kcal_100g",
            "kcal",
            "protein_100g",
            "carbs_100g",
            "fat_100g",
            "nutriscore",
            "created_at",
        ]
        read_only_fields = ["id", "kcal", "created_at"]

    def to_internal_value(self, data):
        if isinstance(data, dict):
            normalized = dict(data)
            for field in ("protein_100g", "carbs_100g", "fat_100g"):
                if normalized.get(field) == "":
                    normalized[field] = None
            for field in ("brand", "off_code", "nutriscore"):
                if normalized.get(field) is None and field in normalized:
                    normalized[field] = ""
            if normalized.get("date") == "":
                normalized.pop("date", None)
            data = normalized
        return super().to_internal_value(data)

    def get_kcal(self, obj) -> float:
        return round(obj.kcal, 1)

    def validate_name(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Food name cannot be empty.")
        return value

    def validate_brand(self, value):
        return value.strip()

    def validate_off_code(self, value):
        return value.strip()

    def validate_date(self, value):
        if value > _today():
            raise serializers.ValidationError("Date cannot be in the future.")
        return value

    def validate_nutriscore(self, value):
        cleaned = value.strip().lower()
        if cleaned and cleaned not in {"a", "b", "c", "d", "e"}:
            raise serializers.ValidationError("Nutri-Score must be one of A, B, C, D, or E.")
        return cleaned

    def create(self, validated_data):
        request = self.context.get("request")
        if "user" not in validated_data and request is not None and request.user.is_authenticated:
            validated_data["user"] = request.user
        validated_data.setdefault("date", _today())
        return super().create(validated_data)


class PortionGuideSerializer(serializers.ModelSerializer):
    personalized_portions = serializers.SerializerMethodField()

    class Meta:
        model = PortionGuide
        fields = [
            "id",
            "title",
            "meal_type",
            "description",
            "vegetables",
            "protein",
            "carbohydrates",
            "reference_kcal",
            "vegetables_grams",
            "protein_grams",
            "carbohydrates_grams",
            "image_url",
            "created_at",
            "updated_at",
            "personalized_portions",
        ]
        read_only_fields = ["id", "created_at", "updated_at", "personalized_portions"]

    def get_personalized_portions(self, guide) -> dict[str, int] | None:
        meal_targets = self.context.get("meal_targets", {})
        target_kcal = meal_targets.get(guide.meal_type)
        if not target_kcal or not all((
            guide.reference_kcal,
            guide.vegetables_grams,
            guide.protein_grams,
            guide.carbohydrates_grams,
        )):
            return None

        scale = target_kcal / guide.reference_kcal
        return {
            "target_kcal": target_kcal,
            "vegetables_grams": round(guide.vegetables_grams * scale),
            "protein_grams": round(guide.protein_grams * scale),
            "carbohydrates_grams": round(guide.carbohydrates_grams * scale),
        }


class ReviewsSerializer(serializers.ModelSerializer):
    date = serializers.DateTimeField(format="%d %b %Y", read_only=True)
    can_edit = serializers.SerializerMethodField()
    can_delete = serializers.SerializerMethodField()

    class Meta:
        model = Reviews
        fields = [
            "id",
            "customer_name",
            "profile_picture",
            "star",
            "content",
            "date",
            "can_edit",
            "can_delete",
        ]
        read_only_fields = [
            "id",
            "customer_name",
            "profile_picture",
            "date",
        ]

    def get_can_edit(self, obj) -> bool:
        request = self.context.get("request")
        if request is None or not request.user.is_authenticated:
            return False
        return obj.created_by_id is not None and obj.created_by_id == request.user.id

    def get_can_delete(self, obj) -> bool:
        request = self.context.get("request")
        if request is None or not request.user.is_authenticated:
            return False
        return request.user.is_superuser or (
            obj.created_by_id is not None and obj.created_by_id == request.user.id
        )

    def validate_star(self, value):
        value = strip_tags(value).strip()
        valid_stars = {choice[0] for choice in Reviews.STAR_CHOICES}
        if value not in valid_stars:
            raise serializers.ValidationError("Rating must be between 1 and 5 stars.")
        return value

    def validate_content(self, value):
        value = strip_tags(value).strip()
        if not value:
            raise serializers.ValidationError("The review cannot contain only HTML tags.")
        return value

    def create(self, validated_data):
        request = self.context.get("request")
        if (
            "created_by" not in validated_data
            and request is not None
            and request.user.is_authenticated
        ):
            validated_data["created_by"] = request.user

        if not validated_data.get("customer_name"):
            user = validated_data.get("created_by")
            if user is not None:
                raw_name = strip_tags(user.first_name).strip() if user.first_name else ""
                validated_data["customer_name"] = (raw_name or "Admin")[:25]
            else:
                validated_data["customer_name"] = "Guest"

        return super().create(validated_data)
