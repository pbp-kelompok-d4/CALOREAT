from django.urls import path
from rest_framework.authtoken import views as authtoken_views
from main import api_views, auth_api_views

app_name = "api"
urlpatterns = [
    path("portion-guides/", api_views.portion_guide_list, name="portion-guide-list"),
    path("portion-guides/<int:guide_id>/", api_views.portion_guide_detail, name="portion-guide-detail"),

    path("reviews/", api_views.review_list, name="review-list"),
    path("reviews/<uuid:review_id>/", api_views.review_detail, name="review-detail"),

    path("catalog/", api_views.catalog_list, name="catalog-list"),

    path("calorie/profile/", api_views.calorie_profile_detail, name="calorie-profile"),
    path("calorie/entries/", api_views.calorie_entry_list, name="calorie-entry-list"),
    path("calorie/entries/<int:entry_id>/", api_views.calorie_entry_detail, name="calorie-entry-detail"),
    path("calorie/summary/", api_views.calorie_summary, name="calorie-summary"),
    path("calorie/summary/week/", api_views.calorie_week_summary, name="calorie-week-summary"),
    path("calorie/foods/search/", api_views.calorie_food_search, name="calorie-food-search"),
    path("calorie/foods/barcode/<str:code>/", api_views.calorie_food_barcode, name="calorie-food-barcode"),

    path("auth/token/", authtoken_views.obtain_auth_token, name="api_token_auth"),
    path("auth/register/", auth_api_views.api_register, name="auth-register"),
    path("auth/login/", auth_api_views.api_login, name="auth-login"),
    path("auth/logout/", auth_api_views.api_logout, name="auth-logout"),
    path("auth/me/", auth_api_views.api_me, name="auth-me"),
]
